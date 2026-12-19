# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for one default-off flag of the new-founding driver: the round flag turns on the nine switches of the round for one run, gives the lift every part's line-id range from the run's own tables, passes the held rows'
# own times, and the candidates it writes are pinned beside the pins of the switch-off output; the lines where a held row's own value replaces the pack twin's are listed and read back).
# NON-GOAL: no offensive capability — these tests run the driver over scratch copies and read the files it writes. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RR1A - THE ROUND'S RE-RUN, PART ONE (tools/refound/new_founding.py, the flag --round), RE-CUT 3.

Plan sha256 a8789fccb352579b8e79028bfc6bedf559e222399751cd6152c00c305ee232d5 (mtr's re-cut 3, mgr's dispatch :9028). The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.
HOST ONLY. Every expected figure is typed by hand from the unit's runs (A0-census-recut3.txt, CANDIDATES-recut3.txt), taken by command before this module was written (rule 16). The READERS below are written apart from the driver:
they read the candidate files (lines, names, blobs, HELD-INTERIM.tsv, HELD-WORLD-TRANSLATED.tsv) and the old rows, never the driver's own books.

  T0   static: the flag is default OFF; the nine switches it sets; every switch is off at import and is restored after a round block, after a raise included; lift's CHAIN_PARTS is not touched by a run (AWIG-LF1: lift.part_of reads the ranges a caller passes before its constants, so no constant is set aside)
  T1   OFF IS UNCHANGED (A2 i): the driver without the flag writes the bytes the five switch-off pinning modules pin; with every switch off each part's own range equals its constant (stop (i))
  T2   THE PINS (A2 vii): the round's pack candidate (inline and by reference), the held world's candidate and the names files, by sha256; the driver's own range check passes
  T3   NO LINE LOST (A2 ii): the pack candidates are the switch-off candidates plus their added lines; the held candidate is the switch-off candidate plus its added lines less the 47 lines that leave, each given to its
       held row, each read back to the held row's own value; PLANT 1 (a part's range set back to its constant, a line taken out of a copy) is red from green
  T4   THE TIMES (A2 iv): each held row's own line decodes to the row's own three times; every other line carries the stand-in; a held line put back to the stand-in on a copy is named
  T5   ON REACHES THE RUN (A2 v): each census example of TH1's switches, TH1B's rows and NB1's four births is read by its field from the round's candidates; F-BTYPE is FORM (listed, neither red nor a pass)
  T6   ONE ID PER HELD OBJECT (A2 vi): every object the held world creates more than once has one object id on all its creation lines; TICK-POLICY's two lines
  T7   THE UNBORN CHECK (H4) reads 'not checked, 0 unborn' with the births on, never a pass
  T8   THE RANGE CHECK can fail: a part whose ids are not one run, a part inside a band, parts that overlap, are each red

  AWIG-RR1E (the held envelope written and the levels' order carried, ONE switch RR1E_ENVELOPE that --round passes: the round's list is now TEN) moved this module's pins and figures, by arithmetic: the pack's candidates are 3717 lines (3696 + 21 level lines, none lost),
  the held candidate 7176 (5965 + 1211: 5 births, 3 x 388 links, the signature's 2, the levels' 40; none lost); tests/test_awigos_rr1e_the_held_envelope.py pins that. The control of the figures is the round as RR1K closed it (ROUND_RR1K).
  AWIG-RR1K (T4B's value-kind lines keyed on the held row's own definition, G-SLOT out of the round) moved the HELD pins and figures of this module again, by arithmetic, and the round's switch list (TH1_SLOT out, OK_OWN_KINDS in; still nine): the round's held
  candidate is 5965 lines (RR1G's 5984 less the 17 value-kind lines of 13 held rows and G-SLOT's 2); 76 lines leave the switch-off candidate; 645 are added; tests/test_awigos_rr1k_the_false_facts_removed.py pins that.
  AWIG-RR1G (the literal step, behind --literal-step, which --round passes) moved the HELD pins of this module and no other: the round's held candidate now writes each of six held rows with its own value where the pack twin's
  stood (12 lines leave, 12 landing lines come: tests/test_awigos_rr1g_the_literal_step.py pins that step); RR1A's own held candidate (03eff6e6) is that module's control.
  NOT IN THIS MODULE: the literal step itself (tests/test_awigos_rr1g_the_literal_step.py); the fact census (AWIG-RR1B).
"""
import collections
import contextlib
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
NFTOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")      # tools/refound/new_founding.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVID, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")

# ---- typed by hand from the unit's runs, taken by command before this module was written ---------------------------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
OFF = DR.pins(inline="off-inline", byref="off-byref", held="off-byref")          # NOTE[RR1O] was five hash literals; the switch-off figures are read from the file
ROUND = DR.pins(inline="round-inline", byref="round-byref", held="round-byref")          # NOTE[RR1O] was five hash literals; the round's figures are read from the file
ROUND_LINES = {"pack": DR.figure_int("round-byref", "pack-candidate", "lines"), "held": DR.figure_int("round-byref", "held-candidate", "lines")}          # NOTE[RR1O] was typed 3830 / 7015
OFF_LINES = {"pack": DR.figure_int("off-byref", "pack-candidate", "lines"), "held": DR.figure_int("off-byref", "held-candidate", "lines")}          # NOTE[RR1O] was typed 3288 / 5145
PACK_ADDED = ROUND_LINES["pack"] - OFF_LINES["pack"]          # NOTE[RR1O] the lines the round adds to the pack candidate, none lost: the difference of two file figures (was typed 542)
HELD_LEFT = 77                            # the lines that leave it: 47 (45 distinct): 35 where a held row's own value replaces the twin's, 12 where a check's instance link and its field line become one line; and, AWIG-RR1G, 12 of the pack twin's blob and link; and, AWIG-RR1K, 17 value-kind lines the pack twin's definition wrote onto 13 held rows whose own definition has no param_kinds lines
HELD_ADDED = ROUND_LINES["held"] - OFF_LINES["held"] + HELD_LEFT          # NOTE[RR1O] the lines the round adds to the held candidate: the difference of two file figures plus the lines that leave (was typed 1947)
LEFT_BY_ROW = {25: 2, 38: 2, 73: 1, 74: 1, 84: 6, 85: 7, 86: 4, 87: 4, 96: 2, 97: 1, 101: 1, 104: 2, 109: 7, 127: 1, 131: 3, 134: 1, 136: 1, 137: 1, 138: 1, 139: 1, 150: 2, 151: 2, 194: 1, 207: 1, 259: 4, 260: 4, 261: 2, 262: 2, 272: 2, 279: 2, 307: 4, 351: 2}          # held old row -> lines that leave it (sum 77); AWIG-RR1M: old rows 97, 131, 272, 307 gain 1, 3, 2, 4: the lines that cited the pack twin's cite (SOP; FS-LAW-NAMESPACE) now cite the operation row's own rule
KIND_ROWS = (73, 74, 96, 101, 109, 127, 134, 136, 137, 138, 139, 150, 151)          # AWIG-RR1K: the 13 held rows whose own definition has no param_kinds: the pack twin's value-kind lines (17) leave them
TWIN_BLOBS = ("blob:93fdb2f92aa5", "blob:8a2efdf4d99b", "blob:10b1fdac0767", "blob:31c8a7e04444")          # AWIG-RR1G: the four pack twin blobs whose lines leave (TICK-POLICY, FS-LAW-MOUNT, VERIFY-ACCOUNT, CELL-LAW)
LIT_ROWS = (25, 38, 194, 207, 351)       # AWIG-RR1G: the rows whose only leaving lines are the pack twin's blob and link (held old row 109 loses these two as well as its four inputs)
HELD_ROWS = 388
STAND_IN = "1A72Ui0000000"
SWITCHES = DR.switch_list("round-byref")          # NOTE[RR1O] the round's switch list as the file holds it (was an eleven-name tuple typed here)
# each part's first to last line id: the constants lift.py reads (switches off) and the run's own tables (the round)
RANGES_OFF = {"R1": (2392, 2900), "R2": (2901, 3006), "G1": (3007, 3021), "H1": (3022, 3101), "KY1": (3156, 3435)}
RANGES_ROUND = {"R1": (2392, 3025), "R2": (3026, 3184), "G1": (3185, 3200), "H1": (3201, 3280), "KY1": (3361, 3640)}          # AWIG-RR1K: G-SLOT's two lines no longer stand in KY1
ROUND_PARTS = ("R1", "R2", "G1", "H1", "KY1")

SCRATCH = []
STATE = {}
ID = re.compile(r"z\.[0-9A-Za-z]+")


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


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-rr1a-")
    SCRATCH.append(d)
    return d


NF = load("awigos_rr1a_driver_under_test", NFTOOL)
TG = NF.tg
LF = NF.L
TC = load("awigos_rr1a_time_codec", os.path.join(REPO, "tools", "refound", "time_codec.py"))


def setUpModule():
    d = scratch()
    held, pack, stream = os.path.join(d, "held-copy.jsonl"), os.path.join(d, "pack-copy.json"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(PACK, pack)
    shutil.copyfile(STREAM, stream)
    assert sha(pack) == PACK_SHA, "the scratch copy is not the founding pack"
    assert md5(held) == HELD_MD5, "the scratch copy is not the held world"
    STATE.update(dir=d, pack=pack, held=held, stream=stream, runs={})


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def driver_run(name, extra, hook=None):
    """The driver over the scratch copies, in this process (the checks of the driver run, the own checks skipped: they write no byte of a candidate). -> (the run's folder, a small result dict); cached by name.
    hook: a callable run inside the block that takes the result of NF.run (it may read the big keys the cache does not keep)."""
    if name not in STATE["runs"]:
        out = os.path.join(STATE["dir"], name)
        a = NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", out, "--skip-own-checks"] + extra)
        res = NF.run(a)
        ctx = res["ctx"]
        small = {"checks": res["checks"], "red": res["red"], "build_ranges": dict(res["build"]["ranges"]), "held_ranges": dict(getattr(ctx, "held_ranges", {})),
                 "chain_parts_after": LF.CHAIN_PARTS}
        STATE["runs"][name] = (out, small)
    return STATE["runs"][name]


def off_byref():
    return DR.run("off-byref")          # NOTE[RR1O] the shared run, one per key per tree state


def off_inline():
    return DR.run("off-inline")          # NOTE[RR1O] the shared run


def round_byref():
    return DR.run("round-byref")          # NOTE[RR1O] the shared run


def round_inline():
    return DR.run("round-inline")          # NOTE[RR1O] the shared run


# ---- readers, written apart from the driver ----------------------------------------------------------------------------------------------------------------------------------------------------
def names_of(d):
    out = {}
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh:
            a, _s, b = ln.rstrip("\n").partition("\t")
            out[a] = b
    return out


def lines_of(d):
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8") as fh:
        return [x for x in fh.read().split("\n") if x]


def keyed(d):
    """Each line of a candidate as (its first five pieces, its payload), every z.<id> given its name; a payload slot that is a hash is read through the blob it names. The three time pieces are NOT in the key."""
    names = names_of(d)
    sub = lambda t: ID.sub(lambda m: "<" + names.get(m.group(0), m.group(0)) + ">", t)
    out = []
    for ln in lines_of(d):
        head, tab, pay = ln.partition("\t")
        toks = head.split(" ")
        body = ""
        if tab:
            if re.fullmatch(r"sha256:[0-9a-f]{64}", pay):
                bp = os.path.join(d, "blobs", pay[7:])
                with open(bp, encoding="utf-8") as fh:
                    body = "BLOB[" + sub(fh.read()) + "]"
            else:
                body = sub(pay)
        out.append((" ".join(sub(t) for t in toks[:5]), body))
    return out


def lost_and_added(off_dir, on_dir):
    a, b = collections.Counter(keyed(off_dir)), collections.Counter(keyed(on_dir))
    return b - a, a - b


def time_pieces(ln):
    return ln.partition("\t")[0].split(" ")[5:8]


def rows_to_lines(d):
    """HELD-WORLD-TRANSLATED.tsv -> {old row: [its own line number, the numbers of the lines cut over it]} (1-based line numbers of candidate-founding.lines)."""
    out = {}
    with open(os.path.join(d, "HELD-WORLD-TRANSLATED.tsv"), encoding="utf-8") as fh:
        for ln in fh.read().split("\n")[1:]:
            if ln.strip():
                c = ln.split("\t")
                out[int(c[0])] = [int(c[2])] + [int(x) for x in c[4].split(",") if x.strip().isdigit()]
    return out


def row_counters(d):
    """{old row: Counter of the keys of its lines}, from the keyed lines and the row-to-lines table."""
    ks = keyed(d)
    return dict((n, collections.Counter(ks[k - 1] for k in ls)) for n, ls in rows_to_lines(d).items())


class Cand(object):
    """A candidate read by field: pieces 1 to 5 of each line with the ids named; HELD-INTERIM.tsv rows."""
    def __init__(self, d):
        self.d = d
        nm = names_of(d)
        sub = lambda t: ID.sub(lambda m: nm.get(m.group(0), m.group(0)), t)
        self.lines = [tuple(sub(x) for x in ln.partition("\t")[0].split(" ")[:5]) for ln in lines_of(d)]
        self.hi = []
        p = os.path.join(d, "HELD-INTERIM.tsv")
        with open(p, encoding="utf-8") as fh:
            for ln in fh.read().split("\n")[1:]:
                if ln.strip():
                    c = ln.split("\t")
                    self.hi.append((json.loads(c[5]), json.loads(c[6])))

    def line(self, action=None, obj=None, target=None):
        return [(i, l) for i, l in enumerate(self.lines, 1) if (action is None or l[1] == action) and (obj is None or l[2] == obj) and (target is None or l[3] == target)]

    def hrow(self, obj, target):
        return [p for r, p in self.hi if r.get("object") == obj and r.get("target") == target]


def pack_rows():
    with open(PACK, encoding="utf-8") as fh:
        return [r for st in json.load(fh)["steps"] for r in st["records"]]


def held_rows():
    with open(HELD_WORLD, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


CHK_FIELD = re.compile(r"^<([^<>]+)>:<([^<>]+)>-")


def check_fields_on(counter, cname):
    """The top-level fields of the check named cname that the lines of one row (a Counter of keys) express: lines whose target is `<cname>:<field>-<value>`."""
    fs = set()
    for (head, _body) in counter:
        t = head.split(" ")
        m = CHK_FIELD.match(t[3])
        if t[1] == "<op:CREATE-RELATIONSHIP>" and m and m.group(1) == cname:
            fs.add(m.group(2).split(".")[0])
    return fs


class T0Static(unittest.TestCase):
    def test_flag_is_default_off_and_names_the_ten_switches(self):
        a = NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o"])
        self.assertFalse(a.round)
        self.assertEqual(tuple(NF.ROUND_SWITCHES), SWITCHES)
        self.assertEqual(tuple(SWITCHES[:len(tuple(k for k in TG.TH1_SWITCHES if k != "TH1_SLOT"))]), tuple(k for k in TG.TH1_SWITCHES if k != "TH1_SLOT"))          # AWIG-RR1K, AWIG-RR1E

    def test_every_switch_is_off_here_and_restored_after_a_round_block_and_after_a_raise(self):
        self.assertEqual([getattr(TG, k) for k in SWITCHES], [False] * len(SWITCHES))
        with NF.round_on(True):
            self.assertEqual([getattr(TG, k) for k in SWITCHES], [True] * len(SWITCHES))
        self.assertEqual([getattr(TG, k) for k in SWITCHES], [False] * len(SWITCHES))
        with self.assertRaises(RuntimeError):
            with NF.round_on(True):
                raise RuntimeError("a raise inside the round block")
        self.assertEqual([getattr(TG, k) for k in SWITCHES], [False] * len(SWITCHES))
        with NF.round_on(False):
            self.assertEqual([getattr(TG, k) for k in SWITCHES], [False] * len(SWITCHES))

    def test_lifts_chain_parts_are_not_touched_by_a_round_block_a_raise_included_and_the_workaround_is_gone(self):
        # AWIG-LF1: the driver no longer sets R1, R2 and G1 aside (chain_parts_kept and use_round_ranges are removed); lift.part_of reads the passed ranges first
        base = LF.CHAIN_PARTS
        self.assertEqual(NF.BASE_CHAIN_PARTS, base)
        self.assertEqual(dict((n, (a, b)) for a, b, n in base if n in ("R1", "R2", "G1")), dict((n, RANGES_OFF[n]) for n in ("R1", "R2", "G1")))
        self.assertFalse(hasattr(NF, "chain_parts_kept"))
        self.assertFalse(hasattr(NF, "use_round_ranges"))
        with self.assertRaises(RuntimeError):
            with NF.round_on(True):
                self.assertEqual([n for _a, _b, n in LF.CHAIN_PARTS if n in ("R1", "R2", "G1")], ["R1", "R2", "G1"])
                self.assertEqual(LF.part_of("R2500", ()), "R1")
                raise RuntimeError("a raise inside the run")
        self.assertEqual(LF.CHAIN_PARTS, base)
        self.assertEqual(LF.part_of("R2500", ()), "R1")

    def test_a_range_passed_for_a_part_wins_over_the_constant_that_overlaps_it(self):
        # AWIG-LF1: lift.part_of reads the ranges a caller passes BEFORE its constants, so a passed range is never shadowed (before, the constant answered first and the driver set R1, R2 and G1 aside)
        parts = ((2392, 3025, "R1"), (3026, 3184, "R2"), (3185, 3200, "G1"))
        self.assertEqual(LF.part_of("R2950", parts), "R1")          # R1's own line (the constant R2 spans 2901 to 3006)
        self.assertEqual(LF.part_of("R3100", parts), "R2")
        self.assertEqual(LF.part_of("R3190", parts), "G1")
        self.assertEqual(LF.part_of("R2950", ()), "R2")             # no range passed: the constant answers, as it always did
        self.assertEqual(LF.part_of("R2500", parts), "R1")          # a line inside a passed range and the constant that agrees

    def test_held_parts_off_are_the_constants_and_the_round_takes_the_tables_ranges(self):
        class A(object):
            round = False
        class C(object):
            held_ranges = {"H1": (3201, 3280, 80), "KY1": (3361, 3642, 282)}
        self.assertEqual(NF.held_parts(C, A), NF.HELD_PARTS)
        A.round = True
        self.assertEqual(NF.held_parts(C, A), ((3201, 3280, "H1"), (3361, 3642, "KY1")))
        self.assertEqual(NF.HELD_PARTS, ((3022, 3101, "H1"), (3156, 3435, "KY1")))


class T1OffUnchanged(unittest.TestCase):
    def test_the_driver_without_the_flag_writes_the_pinned_switch_off_bytes(self):
        out, res = off_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), OFF["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), OFF["pack_ns"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), OFF["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), OFF["held_ns"])
        self.assertEqual(res["red"], 0)
        out2, res2 = off_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), OFF["inline_cs"])
        self.assertEqual(res2["red"], 0)
        self.assertEqual([res["switches_after"][k] for k in SWITCHES], [False] * len(SWITCHES))          # NOTE[RR1O] read where the run was made
        self.assertEqual(LF.CHAIN_PARTS, NF.BASE_CHAIN_PARTS)
        self.assertEqual(res["chain_parts_after"], NF.BASE_CHAIN_PARTS)

    def test_with_every_switch_off_each_parts_own_range_equals_its_constant(self):
        out, res = off_byref()
        got = dict((k, tuple(v[:2])) for k, v in res["build_ranges"].items())
        got.update(dict((k, tuple(v[:2])) for k, v in res["held_ranges"].items()))
        self.assertEqual(got, RANGES_OFF)
        names = [n for n, _ok, _l in res["checks"]]
        self.assertFalse([n for n in names if "EVERY PART'S LINE-ID RANGE" in n], "the range check is a round-only check: the switch-off CHECKS.txt is as it was")


class T2Pins(unittest.TestCase):
    def test_the_rounds_candidates_by_sha256(self):
        out, res = round_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), ROUND["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), ROUND["pack_ns"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), ROUND["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), ROUND["held_ns"])
        out2, _ = round_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), ROUND["inline_cs"])
        self.assertEqual(sha(os.path.join(out2, "candidate-names.tsv")), ROUND["pack_ns"])
        self.assertEqual(len(lines_of(out)), ROUND_LINES["pack"])
        self.assertEqual(len(lines_of(os.path.join(out, "held"))), ROUND_LINES["held"])
        self.assertNotEqual(ROUND["byref_cs"], OFF["byref_cs"])
        self.assertNotEqual(ROUND["held_cs"], OFF["held_cs"])

    def test_the_driver_reports_no_red_check_and_two_runs_byte_equal(self):
        out, res = round_byref()
        self.assertEqual(res["red"], 0, [n for n, ok, _l in res["checks"] if ok is False])
        two = [x for n, ok, ls in res["checks"] if n.startswith("(v) TWO RUNS") for x in ls]
        self.assertTrue(two and two[0].startswith("PASS"), two)
        self.assertEqual([res["switches_after"][k] for k in SWITCHES], [False] * len(SWITCHES))          # NOTE[RR1O] read where the run was made
        self.assertEqual(res["chain_parts_after"], NF.BASE_CHAIN_PARTS)

    def test_each_parts_own_range_in_the_round_is_the_tables_and_the_drivers_range_check_passes(self):
        out, res = round_byref()
        got = dict((k, tuple(v[:2])) for k, v in res["build_ranges"].items())
        got.update(dict((k, tuple(v[:2])) for k, v in res["held_ranges"].items()))
        self.assertEqual(got, RANGES_ROUND)
        for k, v in list(res["build_ranges"].items()) + list(res["held_ranges"].items()):
            self.assertEqual(v[1] - v[0] + 1, v[2], "%s: its ids form one run" % k)
        rc = [(n, ok, ls) for n, ok, ls in res["checks"] if "EVERY PART'S LINE-ID RANGE" in n]
        self.assertEqual(len(rc), 1)
        self.assertIs(rc[0][1], True, rc[0][2])
        self.assertTrue(all(x.startswith("PASS") for x in rc[0][2]), rc[0][2])


class T3NoLineLost(unittest.TestCase):
    def test_pack_candidate_by_reference_is_the_switch_off_candidate_plus_its_added_lines(self):
        off, _ = off_byref()
        on, _ = round_byref()
        added, lost = lost_and_added(off, on)
        self.assertEqual(sum(lost.values()), 0, list(lost)[:5])
        self.assertEqual(sum(added.values()), PACK_ADDED)
        self.assertEqual(len(lines_of(on)), len(lines_of(off)) + PACK_ADDED)

    def test_pack_candidate_inline_is_the_switch_off_candidate_plus_its_added_lines(self):
        off, _ = off_inline()
        on, _ = round_inline()
        added, lost = lost_and_added(off, on)
        self.assertEqual(sum(lost.values()), 0, list(lost)[:5])
        self.assertEqual(sum(added.values()), PACK_ADDED)

    def test_plant_a_line_taken_out_of_a_copy_is_named(self):
        off, _ = off_byref()
        on, _ = round_byref()
        d = scratch()
        shutil.copyfile(os.path.join(on, "candidate-names.tsv"), os.path.join(d, "candidate-names.tsv"))
        shutil.copytree(os.path.join(on, "blobs"), os.path.join(d, "blobs"))
        ls = lines_of(on)
        victim = ls[1005]          # KL1: was ls[1000], then ls[1016] (the rows that enter before it move the same row on); from version 3 part 4b the rows at 1012 and after are rows the round adds (the 96 kind links among them), whose loss the multiset does not count as lost, so a row of the old candidate before them is taken, read by a probe over this module's own helpers
        with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(ls[:1005] + ls[1006:]) + "\n")
        added, lost = lost_and_added(off, d)
        self.assertEqual(sum(lost.values()), 1)
        names = names_of(on)
        want = " ".join(ID.sub(lambda m: "<" + names.get(m.group(0), m.group(0)) + ">", t) for t in victim.partition("\t")[0].split(" ")[:5])
        self.assertIn(want, [k[0] for k in lost])

    def left_by_row(self, off_h, on_h):
        """{old row: Counter of the keys that fell in that row's lines}, for the lines that left the candidate as a whole (a line that moved from one row to another has not left)."""
        glob = collections.Counter(keyed(off_h)) - collections.Counter(keyed(on_h))
        co, cn = row_counters(off_h), row_counters(on_h)
        out = collections.defaultdict(collections.Counter)
        for key, c in glob.items():
            left = c
            for n in sorted(co):
                d = co[n][key] - cn.get(n, collections.Counter())[key]
                if d > 0 and left > 0:
                    t = min(d, left)
                    out[n][key] += t
                    left -= t
            self.assertEqual(left, 0, key)
        return out, glob

    def test_held_candidate_is_the_switch_off_candidate_plus_its_added_lines_less_the_47_that_leave(self):
        off, _ = off_byref()
        on, _ = round_byref()
        offh, onh = os.path.join(off, "held"), os.path.join(on, "held")
        added, lost = lost_and_added(offh, onh)
        self.assertEqual(sum(lost.values()), HELD_LEFT)
        self.assertEqual(sum(added.values()), HELD_ADDED)
        self.assertEqual(len(lines_of(onh)), len(lines_of(offh)) + HELD_ADDED - HELD_LEFT)
        by_row, glob = self.left_by_row(offh, onh)
        self.assertEqual(dict((n, sum(c.values())) for n, c in by_row.items()), LEFT_BY_ROW)
        ops, objs = set(), set()
        for key in glob:
            t = key[0].split(" ")
            o = re.sub(r"^<(blob:chk:)?op:([A-Z-]+)(:\d+)?>.*$", r"\2", t[2])
            (ops if o != t[2] else objs).add(o)
        self.assertEqual(ops, {"COMMS-SEND", "COMMS-RECV", "COMMS-CLOSE", "SHM-GRANT", "USE-TERM", "VERIFY-ACCOUNT", "AMEND-BUDGET", "MEM-GRANT", "CREATE-RULE", "DICT-ENTRY", "FILE-TRUNCATE", "FILE-XATTR-SET", "FILE-XATTR-LAW", "FILE-LOCK", "FILE-UNLOCK", "FILE-READ-AGGREGATE", "DECLARE-INTAKE", "DEVICE-INTAKE-COVER", "REVIEW", "FILE-RENAME"})          # AWIG-RR1K: and the twelve operations of the 17 value-kind lines; AWIG-RR1M: and the two operations whose checks the band writes (old rows 97, 131, 272, 307)
        for o in objs:          # AWIG-RR1G: the lines that are not an operation's are the pack twin's blob births and links of the literal step (four twin blobs)
            self.assertTrue(any(b in o for b in TWIN_BLOBS), o)

    def test_each_row_that_loses_a_line_reads_back_to_its_own_checks_inputs_and_landing(self):
        # for each (old row, check) a leaving line belongs to, the fields of that check which the round's lines of the row express equal the fields of the row's OWN check(s) of that name
        # (fields the candidate never expresses for that check name are left out of both sides); for the rows with landing lines, the landing lines read back to the row's own payload_from
        off, _ = off_byref()
        on, _ = round_byref()
        offh, onh = os.path.join(off, "held"), os.path.join(on, "held")
        H = held_rows()
        P = pack_rows()
        cn = row_counters(onh)
        ks = keyed(onh)
        rtl = rows_to_lines(onh)
        check_names = set()
        for r in H + P:
            if r.get("action") == "CREATE-OP":
                for c in (r.get("payload", {}).get("definition", {}).get("checks") or []):
                    check_names.add(c["check"])
        expressed = collections.defaultdict(set)
        for (head, _b) in keyed(offh):
            t = head.split(" ")
            m = CHK_FIELD.match(t[3])
            if t[1] == "<op:CREATE-RELATIONSHIP>" and m and m.group(1) in check_names:
                expressed[m.group(1)].add(m.group(2).split(".")[0])
        by_row, _glob = self.left_by_row(offh, onh)
        touched = set()
        for n, cnt in by_row.items():
            for (head, body) in cnt:
                t = head.split(" ")
                m = CHK_FIELD.match(t[3])
                b = re.match(r"^<([^<>]+)>$", t[3])
                mo = re.match(r"<blob:chk:op:([^:>]+):(\d+)>", t[2])
                if m and m.group(2) != "value-kind" and m.group(1) in check_names:          # AWIG-RR1K: a value-kind line of an input that shares a check's name (ceiling) is not a check's field
                    touched.add((n, m.group(1)))
                elif b and b.group(1) in check_names:
                    touched.add((n, b.group(1)))
                elif mo:
                    twin = [r for r in P if r.get("action") == "CREATE-OP" and r.get("object") == "op:" + mo.group(1)][-1]
                    touched.add((n, twin["payload"]["definition"]["checks"][int(mo.group(2))]["check"]))
        self.assertTrue(touched)
        self.assertEqual(sorted(set(n for n, _c in touched)), sorted(set(LEFT_BY_ROW) - set(KIND_ROWS) - set(LIT_ROWS)))          # every leaving row but the 13 of the value-kind lines (an input kind, not a check; 109 is one) and the rows of the literal step (a value, not a check) is reached through a check
        for n, cname in sorted(touched):
            own = set()
            for c in H[n - 1]["payload"]["definition"].get("checks") or []:
                if c.get("check") == cname:
                    own |= set(k.split(".")[0] for k in c) - {"check", "cite"}
            self.assertEqual(check_fields_on(cn[n], cname), own & expressed[cname], "held old row %d, check %s" % (n, cname))
        for n in LEFT_BY_ROW:
            land = [re.match(r"^<([^<>]+)>:payload$", ks[k - 1][0].split(" ")[3]).group(1) for k in sorted(rtl[n]) if re.match(r"^<[^<>]+>:payload$", ks[k - 1][0].split(" ")[3])]
            if land:
                self.assertEqual(land, H[n - 1]["payload"]["definition"].get("payload_from"), "held old row %d: the landing lines read back to its payload_from" % n)

    def test_verify_account_old_row_109_declares_its_two_inputs_where_the_twin_declared_four(self):
        off, _ = off_byref()
        on, _ = round_byref()
        co, cn = row_counters(os.path.join(off, "held")), row_counters(os.path.join(on, "held"))
        H = held_rows()
        self.assertEqual(H[108]["payload"]["definition"]["payload_from"], ["account", "evidence_hash"])
        self.assertEqual(sorted((H[283]["payload"]["definition"]["params"])), ["account", "evidence_hash", "evidence_kind", "target"])          # the twin (old row 284) declares four

        def inputs(counter):
            out = set()
            for (head, _b) in counter:
                t = head.split(" ")
                m = re.match(r"^<([^<>]+)>:(object|content|<optional>-<yes>)$", t[3])
                if t[1] == "<op:CREATE-RELATIONSHIP>" and t[2] == "<op:VERIFY-ACCOUNT>" and m:
                    out.add(m.group(1))
            return out
        self.assertEqual(inputs(co[109]), {"account", "evidence_hash", "target", "evidence_kind"})
        self.assertEqual(inputs(cn[109]), {"account", "evidence_hash"})
        self.assertEqual(inputs(cn[284]), {"account", "evidence_hash", "target", "evidence_kind"})
        gone = collections.Counter(dict((k, c) for k, c in (co[109] - cn[109]).items() if k[0].split(" ")[1] == "<op:CREATE-RELATIONSHIP>"))          # the inputs' lines; AWIG-RR1G: the twin's description blob and link leave too and are not inputs
        self.assertEqual(sorted(k[0].split(" ")[3] for k in gone), sorted(["<target>:content", "<target>:<optional>-<yes>", "<evidence_kind>:content", "<evidence_kind>:<optional>-<yes>", "<target>:<value-kind>-<text>", "<evidence_kind>:<value-kind>-<text>"]))          # AWIG-RR1K: and the twin's two value-kind lines leave too
        # the residual of AWIG-RR1G's finding is gone (AWIG-RR1K): no value-kind line of the twin's inputs stands on row 109
        resid = sorted(k[0].split(" ")[3] for k in cn[109] if k[0].split(" ")[3] in ("<target>:<value-kind>-<text>", "<evidence_kind>:<value-kind>-<text>"))
        self.assertEqual(resid, [])

    def test_plant_1_a_part_set_back_to_its_constant_range_loses_lines_that_no_list_names(self):
        # PLANT 1 (A2 ii), red from green: the round run with KY1's range at the constant (3156 to 3435) instead of its table's (3361 to 3642): the 166 member lines of the attestations leave as well as the 47
        orig = NF.held_parts

        def planted(ctx, a):
            return tuple((3156, 3435, n) if n == "KY1" else (lo, hi, n) for lo, hi, n in orig(ctx, a))
        NF.held_parts = planted
        try:
            out, _res = driver_run("plant1-ky1", ["--round", "--by-reference", "--held-world-candidate"])
        finally:
            NF.held_parts = orig
        off, _ = off_byref()
        on, _ = round_byref()
        _a, lost_ctl = lost_and_added(os.path.join(off, "held"), os.path.join(on, "held"))
        _a, lost_plant = lost_and_added(os.path.join(off, "held"), os.path.join(out, "held"))
        self.assertEqual(sum(lost_ctl.values()), HELD_LEFT)                  # green: only the listed lines leave
        self.assertEqual(sum(lost_plant.values()), HELD_LEFT + 166)          # red: 166 lines leave that the list does not name
        self.assertTrue((lost_plant - lost_ctl), "the plant names the lines that left")
        self.assertEqual(LF.CHAIN_PARTS, NF.BASE_CHAIN_PARTS)


class T4Times(unittest.TestCase):
    def held_own(self, d):
        """old row -> line number, from the HELD-WORLD-TRANSLATED.tsv the driver wrote (read as a file; the driver's books are not used)."""
        return dict((ls[0], n) for n, ls in rows_to_lines(d).items())

    def check(self, lines, own, rows):
        bad = []
        for k, ln in enumerate(lines, 1):
            t = time_pieces(ln)
            if k in own:
                want = tuple(rows[own[k] - 1][key] for key in ("record_time", "submission_time", "occurrence_time"))
                if tuple(TC.decode_iso(x) for x in t) != want:
                    bad.append(k)
            elif t != [STAND_IN] * 3:
                bad.append(k)
        return bad

    def test_every_held_row_has_its_own_three_times_and_every_other_line_the_stand_in(self):
        on, _ = round_byref()
        hd = os.path.join(on, "held")
        own, rows = self.held_own(hd), held_rows()
        self.assertEqual(len(own), HELD_ROWS)
        self.assertEqual(self.check(lines_of(hd), own, rows), [])
        for ln in lines_of(on):
            self.assertEqual(time_pieces(ln), [STAND_IN] * 3)

    def test_held_line_283_old_row_3_by_the_codec_command(self):
        on, _ = round_byref()
        hd = os.path.join(on, "held")
        own, rows = self.held_own(hd), held_rows()
        k = [k for k, o in own.items() if o == 3][0]
        t = time_pieces(lines_of(hd)[k - 1])
        out = [subprocess.run([sys.executable, os.path.join(REPO, "tools", "refound", "time_codec.py"), "decode", x], capture_output=True, text=True).stdout.strip() for x in t]
        self.assertEqual(out, [rows[2][key] for key in ("record_time", "submission_time", "occurrence_time")])

    def test_plant_one_held_line_put_back_to_the_stand_in_is_named(self):
        on, _ = round_byref()
        hd = os.path.join(on, "held")
        own, rows = self.held_own(hd), held_rows()
        ls = lines_of(hd)
        k = sorted(own)[100]
        head, tab, pay = ls[k - 1].partition("\t")
        toks = head.split(" ")
        toks[5:8] = [STAND_IN] * 3
        planted = list(ls)
        planted[k - 1] = " ".join(toks) + tab + pay
        self.assertEqual(self.check(planted, own, rows), [k])


class T5Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        on, _ = round_byref()
        off, _ = off_byref()
        cls.ONP, cls.ONH = Cand(on), Cand(os.path.join(on, "held"))
        cls.OFFP, cls.OFFH = Cand(off), Cand(os.path.join(off, "held"))
        cls.P, cls.H = pack_rows(), held_rows()

    def test_h1_landing_the_payload_order_of_register_capability(self):
        def order(c):
            return [l[3].split(":")[0] for i, l in c.line(action="op:CREATE-RELATIONSHIP", obj="op:REGISTER-CAPABILITY") if l[3].endswith(":payload")]
        old = self.P[82]["payload"]["definition"]["payload_from"]
        self.assertEqual(order(self.ONP), old)
        self.assertEqual(order(self.OFFP), [])

    def test_g_enf_g_dim_g_kind(self):
        self.assertEqual([x.get("value") for x in self.ONP.hrow("REL-LAW-TWO-ENDS", "param:enforcement")], [self.P[4]["payload"]["enforcement"]])
        self.assertEqual(self.OFFP.hrow("REL-LAW-TWO-ENDS", "param:enforcement"), [])
        self.assertEqual([x.get("value") for x in self.ONP.hrow("cnd:view:2.1.4:0", "param:derive.where.scope_class")], [self.P[210]["payload"]["derive"]["where"]["scope_class"]])
        self.assertEqual(self.OFFP.hrow("cnd:view:2.1.4:0", "param:derive.where.scope_class"), [])
        on = self.ONP.line(action="draft-rule", obj="RECOVER-LAW-GS14:rule-kind-rule")
        self.assertTrue(on and self.P[62]["payload"]["kind"] == "rule")
        self.assertEqual(self.OFFP.line(action="draft-rule", obj="RECOVER-LAW-GS14:rule-kind-rule"), [])

    def test_f_link_r1_and_v1(self):
        self.assertTrue(self.ONP.line(action="op:CREATE-RELATIONSHIP", obj="ROOT-NEG-1", target="space:root:scope"))
        self.assertEqual(self.P[7]["payload"]["scope"], "space:root")
        self.assertEqual(self.OFFP.line(action="op:CREATE-RELATIONSHIP", obj="ROOT-NEG-1", target="space:root:scope"), [])
        self.assertTrue(self.ONP.line(action="op:CREATE-RELATIONSHIP", obj="view:rule-master", target="owner:tier"))
        self.assertEqual(self.P[186]["payload"].get("tier"), "owner")
        self.assertEqual(self.OFFP.line(action="op:CREATE-RELATIONSHIP", obj="view:rule-master", target="owner:tier"), [])

    def test_f_btype_is_form_it_is_listed_and_neither_red_nor_a_pass(self):
        # mtr :9025 (3): the blob's type word serves only the old writing (FORM); its fact, the kind of the value, is the parameter's declared kind (DF1's definition row on word 10).
        # The two example rows: the translator's blob rows for pack:ontology-terms definitions (type word 'json') and relationship ('string'). The candidate holds no trace of the word, with the switch on or off.
        for c in (self.ONP, self.OFFP):
            for term in ("definitions", "relationship"):
                hr = [x for r, x in c.hi if r.get("object") == "pack:ontology-terms" and r.get("target") == "param:" + term]
                self.assertEqual([x.get("blob_type") for x in hr if x.get("blob_type")], [])
        on_lines = [l for i, l in self.ONP.line(action="CREATE-INFO") if l[2].startswith("pack:ontology-terms:definitions-") or l[2].startswith("pack:ontology-terms:relationship-")]
        off_lines = [l for i, l in self.OFFP.line(action="CREATE-INFO") if l[2].startswith("pack:ontology-terms:definitions-") or l[2].startswith("pack:ontology-terms:relationship-")]
        self.assertEqual(on_lines, off_lines)          # TH1_BLOB_TYPE changes not one byte of either candidate

    def test_g_slot_is_out_of_the_round_held_old_row_164_has_no_old_target_row_and_the_rule_kind_declaration_stands(self):
        # AWIG-RR1K: --round no longer passes TH1_SLOT; the old empty target is an expression rule (the target is the object itself), so the round's candidate holds no old-target declaration (G-SLOT's code and flag stay in the table tool)
        self.assertEqual(self.ONH.line(action="op:CREATE-RELATIONSHIP", obj="owner", target="old-target:empty"), [])
        self.assertEqual(self.ONH.line(action="CREATE-INFO", obj="old-target"), [])
        self.assertIsNone(self.H[163].get("target"))
        self.assertEqual(self.OFFH.line(action="op:CREATE-RELATIONSHIP", obj="owner", target="old-target:empty"), [])
        self.assertTrue(self.ONP.line(action="op:CREATE-RELATIONSHIP", obj="op:CREATE-RULE", target="rule-kind:kind"))
        self.assertEqual(self.OFFP.line(action="op:CREATE-RELATIONSHIP", obj="op:CREATE-RULE", target="rule-kind:kind"), [])

    def test_th1b_the_held_op_verify_account_reads_its_own_payload_inputs(self):
        kos = [i for i, r in enumerate(self.H, 1) if r.get("action") == "CREATE-OP" and r.get("object") == "op:VERIFY-ACCOUNT"]
        old = [self.H[k - 1]["payload"]["definition"]["payload_from"] for k in kos]

        def runs(c):
            out, last = [], None
            for i, l in c.line(action="op:CREATE-RELATIONSHIP", obj="op:VERIFY-ACCOUNT"):
                if l[3].endswith(":payload"):
                    if last is not None and i == last + 1:
                        out[-1].append(l[3].split(":")[0])
                    else:
                        out.append([l[3].split(":")[0]])
                    last = i
            return out
        self.assertEqual(runs(self.ONH), old)
        self.assertEqual(runs(self.OFFH), [])

    def test_nb1_the_class_row_the_three_births_and_the_four_held_rows_written(self):
        H = self.H
        cls = [l for i, l in self.ONH.line(action="CREATE-INFO", obj="category_pack") if l[3] == "_" and l[4] == "_"]
        self.assertTrue(cls)
        self.assertEqual([l for i, l in self.OFFH.line(action="CREATE-INFO", obj="category_pack") if l[3] == "_" and l[4] == "_"], [])
        for op, row in (("op:attestation", 163), ("op:dual-audit-record", 166), ("op:dual-audit-b-record", 167)):
            on = self.ONH.line(action="CREATE-OP", obj=op)
            self.assertTrue(on, op)
            self.assertEqual((on[0][1][0], on[0][1][4]), (H[row - 1]["actor"], H[row - 1]["rule_cited"]))
            self.assertEqual(self.OFFH.line(action="CREATE-OP", obj=op), [])
        out, _ = round_byref()
        tr = dict((n, ls[0]) for n, ls in rows_to_lines(os.path.join(out, "held")).items())
        for row in (163, 166, 167, 388):
            self.assertIn(row, tr)
            l = self.ONH.lines[tr[row] - 1]
            self.assertEqual((l[0], l[4], l[1].replace("op:", "", 1).split(":")[0]), (H[row - 1]["actor"], H[row - 1]["rule_cited"], H[row - 1]["action"]))
        with open(os.path.join(out, "held", "HELD-WORLD-LISTED.tsv"), encoding="utf-8") as fh:
            self.assertEqual([x for x in fh.read().split("\n")[1:] if x.strip()], [])


class T6OneIdPerObject(unittest.TestCase):
    def test_every_held_object_created_more_than_once_has_one_object_id(self):
        out, _ = round_byref()
        hd = os.path.join(out, "held")
        rows, ls = held_rows(), lines_of(hd)
        at = dict((n, k[0]) for n, k in rows_to_lines(hd).items())
        groups = collections.defaultdict(list)
        for n, r in enumerate(rows, 1):
            if str(r.get("action", "")).startswith("CREATE-") and isinstance(r.get("object"), str):
                groups[r["object"]].append(n)
        more = dict((o, ns) for o, ns in groups.items() if len(ns) > 1)
        self.assertEqual(len(more), 156)
        bad = []
        for o, ns in more.items():
            ids = set(ls[at[n] - 1].partition("\t")[0].split(" ")[2].split(":")[0] for n in ns if n in at)
            if len(ids) != 1:
                bad.append((o, sorted(ids)))
        self.assertEqual(bad, [])
        tick = [n for n in groups["TICK-POLICY"]]
        self.assertEqual(len(tick), 2)
        self.assertEqual(len(set(ls[at[n] - 1].partition("\t")[0].split(" ")[2] for n in tick)), 1)


class T7UnbornCheck(unittest.TestCase):
    def test_h4_is_not_checked_with_the_births_on_and_is_never_a_pass(self):
        _out, res = round_byref()
        h4 = [(n, ok, ls) for n, ok, ls in res["checks"] if n.startswith("(H4)")]
        self.assertEqual(len(h4), 1)
        n, ok, ls = h4[0]
        self.assertIsNone(ok)
        self.assertIn("not checked, 0 unborn", n)
        self.assertTrue(ls[0].startswith("NOT CHECKED"))
        with open(os.path.join(_out, "CHECKS.txt"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("NOTE  (H4)", text)
        self.assertNotIn("PASS  (H4)", text)
        off_out, off_res = off_byref()
        self.assertTrue([ok for n, ok, ls in off_res["checks"] if n.startswith("(H4)")][0] is True)

    def test_the_real_pack_and_the_held_world_are_unchanged(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)


class T8RangeCheckCanFail(unittest.TestCase):
    def good(self):
        return [("R1", 2392, 3025, 634), ("R2", 3026, 3184, 159), ("G1", 3185, 3200, 16), ("H1", 3201, 3280, 80), ("V1", 3281, 3352, 72), ("KY1", 3361, 3642, 282)]

    def test_one_run_in_order_outside_the_bands_is_green(self):
        ok, lines = NF.part_ranges_check(self.good())
        self.assertTrue(ok, lines)
        self.assertTrue(all(x.startswith("PASS") for x in lines), lines)

    def test_a_part_whose_ids_are_not_one_run_is_red_and_named(self):
        rows = self.good()
        rows[0] = ("R1", 2392, 3025, 633)
        ok, lines = NF.part_ranges_check(rows)
        self.assertFalse(ok)
        self.assertTrue([x for x in lines if x.endswith("R1: its ids do not form one run")], lines)

    def test_a_part_that_reaches_a_band_is_red_and_named(self):
        rows = self.good()
        rows[3] = ("H1", 3201, 9803, 22)
        ok, lines = NF.part_ranges_check(rows)
        self.assertFalse(ok)
        self.assertTrue([x for x in lines if x.startswith("RED  H1: R9803 stands in a band")], lines)

    def test_two_parts_that_overlap_are_red_and_named(self):
        rows = self.good()
        rows[1] = ("R2", 3020, 3184, 165)
        ok, lines = NF.part_ranges_check(rows)
        self.assertFalse(ok)
        self.assertTrue([x for x in lines if "shares ids with or stands before" in x], lines)


if __name__ == "__main__":
    unittest.main()
