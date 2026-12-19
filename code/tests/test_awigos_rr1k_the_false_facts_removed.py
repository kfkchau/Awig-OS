# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for one default-off switch of the table tool and one change to the new-founding driver's round list: an input kind is written onto a held row only when the held row's own definition declares it, and the old empty target is no longer written as a row)
# NON-GOAL: no offensive capability — these tests run the driver over scratch copies and read the files it writes. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RR1K - THE ROUND'S FALSE FACTS REMOVED (tools/refound/table_gen.py, the constant OK_OWN_KINDS; tools/refound/new_founding.py, ROUND_SWITCHES).

Plan sha256 96562d73e0b9bad6e3c3272360755b74cade34436b59627527b74786334288d1 (mtr's cut :9105, mgr's dispatch :9107). The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.
HOST ONLY. Every expected figure is typed by hand from the unit's runs (A0-census.txt, A0-kinds-census.txt, CANDIDATES.txt, REMOVED.tsv), taken by command before this module was written (rule 16). The READERS below are written apart from the driver:
they read the candidate files (lines, names, HELD-WORLD-TRANSLATED.tsv) and the held world and the pack as files, never the driver's own books.

  T0   static: OK_OWN_KINDS is default off and --round sets it; TH1_SLOT is no longer in the round's list and its code and its own flag stay in the table tool; the round sets ten switches since AWIG-RR1E (RR1E_ENVELOPE added to RR1K's nine)
  T1   OFF IS UNCHANGED (A2 i): the driver without the flags writes the bytes the five switch-off pinning modules pin
  T2   THE PACK IS UNCHANGED (A2 ii): with --round the pack's two candidates and the names file are the pins of RR1A and RR1G plus the 21 level lines of AWIG-RR1E (NEW_PACK), by sha256
  T3   ZERO FALSE INPUT KINDS (A2 iii): for every held row, the value-kind lines the round's held candidate states are exactly the pairs of the row's OWN definition.param_kinds (13 rows whose own definition has none state none; the 14 rows whose own
       definition equals the twin's state the same); PLANT 1 (the new switch off on a copy) is red from green: the 17 value-kind lines come back on the 13 rows
  T4   THE LINES REMOVED ARE LISTED (A2 iv): against the round as AWIG-RR1G closed it, exactly 19 lines leave (17 value-kind lines on 13 held rows, G-SLOT's 2 on held row 164), none of the round's is added; the word old-target is in no line and no name
  T5   TWO RUNS BYTE-EQUAL and the real pack and the held world unchanged (A2 vi)
"""
import collections
import hashlib
import importlib.util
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
NFTOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")      # tools/refound/new_founding.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVID = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVID, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")

# ---- typed by hand from the unit's runs, taken by command before this module was written ---------------------------------------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
OFF = DR.pins(inline="off-inline", byref="off-byref", held="off-byref")          # NOTE[RR1O] was five hash literals; read from the file
ROUND_PACK = DR.pins(inline="round-inline-nine-rr1k", byref="round-nine-rr1k")          # NOTE[RR1O] the round's pack candidates before AWIG-RR1E: read from the file
NEW_PACK = DR.pins(inline="round-inline", byref="round-byref")          # NOTE[RR1O] the round's pack candidates now: read from the file
RR1E_MARKS = ("<observer:", "<window:build-", "<device:", "<sha256:b485dbe2", "<level-order>", "<invoker_sig.by>")          # AWIG-RR1E: the lines the envelope switch adds carry one of these in their first five pieces
G_HELD = DR.held_pin("round-nine-rr1a")          # NOTE[RR1O] the round as AWIG-RR1G closed it: read from the file
RR1K_HELD = DR.held_pin("round-nine-rr1k")          # NOTE[RR1O] the round as AWIG-RR1K closed it: read from the file
NEW_HELD = DR.held_pin("round-byref")          # NOTE[RR1O] the round now: read from the file
OLD9 = DR.switch_list("round-nine-rr1a")          # NOTE[RR1O] read from the file (was typed)
ROUND9 = DR.switch_list("round-nine-rr1k")          # NOTE[RR1O] read from the file (was typed)
ROUND10 = DR.switch_list("round-byref-ten-rr1e")          # NOTE[RR1O] read from the file (was ROUND9 + one typed name)
ROUND11 = DR.switch_list("round-byref")          # NOTE[RR1O] read from the file (was ROUND10 + one typed name)
KIND_LINES_BY_ROW = {73: 1, 74: 1, 96: 2, 101: 1, 109: 2, 127: 1, 134: 1, 136: 1, 137: 1, 138: 1, 139: 1, 150: 2, 151: 2}          # held old row -> value-kind lines that leave it (sum 17)
OWN_EQUAL_ROWS = (248, 249, 271, 276, 284, 303, 310, 312, 313, 314, 315, 326, 327, 340)          # held rows whose own definition.param_kinds equals the twin's: their value-kind lines stand
HELD_ROWS = 388

SCRATCH = []
STATE = {}
ID = re.compile(r"z\.[0-9A-Za-z]+")
KIND_LINE = re.compile(r"^<([^<>]+)>:<value-kind>-<([^<>]+)>$")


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
    d = tempfile.mkdtemp(prefix="awigos-rr1k-")
    SCRATCH.append(d)
    return d


NF = load("awigos_rr1k_driver_under_test", NFTOOL)
TG = NF.tg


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


def driver_run(name, extra, patches=()):
    """The driver over the scratch copies, in this process (the own checks skipped: they write no byte of a candidate). patches: [(object, attribute, value)] set for the run and put back after it. -> (the run's folder, a small result dict); cached by name."""
    if name not in STATE["runs"]:
        out = os.path.join(STATE["dir"], name)
        a = NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", out, "--skip-own-checks"] + extra)
        saved = [(o, k, getattr(o, k)) for o, k, _v in patches]
        try:
            for o, k, v in patches:
                setattr(o, k, v)
            res = NF.run(a)
        finally:
            for o, k, v in saved:
                setattr(o, k, v)
        STATE["runs"][name] = (out, {"checks": res["checks"], "red": res["red"]})
    return STATE["runs"][name]


def off_byref():
    return DR.run("off-byref")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def off_inline():
    return DR.run("off-inline")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def round_byref():
    return DR.run("round-byref")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def round_inline():
    return DR.run("round-inline")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def g_byref():
    """The round as AWIG-RR1G closed it: the round's list set back to RR1A's nine switches (TH1_SLOT in, OK_OWN_KINDS out)."""
    return DR.run("round-nine-rr1a")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def plant1_byref():
    """PLANT 1: the new switch off on a copy: the round's list without OK_OWN_KINDS (TH1_SLOT stays out)."""
    return driver_run("plant1-byref", ["--round", "--by-reference", "--held-world-candidate"], patches=[(NF, "ROUND_SWITCHES", tuple(k for k in ROUND10 if k != "OK_OWN_KINDS"))])


# ---- readers, written apart from the driver ---------------------------------------------------------------------------------------------------------------------------------------------------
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
    """Each line as (its first five pieces with every z.<id> given its name, its payload slot as the file holds it)."""
    names = names_of(d)
    sub = lambda t: ID.sub(lambda m: "<" + names.get(m.group(0), m.group(0)) + ">", t)
    out = []
    for ln in lines_of(d):
        head, tab, pay = ln.partition("\t")
        out.append((" ".join(sub(t) for t in head.split(" ")[:5]), pay if tab else ""))
    return out


def rows_to_lines(d):
    """HELD-WORLD-TRANSLATED.tsv -> {old row: [its own line number, the numbers of the lines cut over it]} (1-based)."""
    out = {}
    with open(os.path.join(d, "HELD-WORLD-TRANSLATED.tsv"), encoding="utf-8") as fh:
        for ln in fh.read().split("\n")[1:]:
            if ln.strip():
                c = ln.split("\t")
                out[int(c[0])] = [int(c[2])] + [int(x) for x in c[4].split(",") if x.strip().isdigit()]
    return out


def held_rows():
    with open(HELD_WORLD, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def stated_kinds(d):
    """{old row: sorted [(input, kind)]} the value-kind lines the candidate states for the row (its own line and the lines cut over it), when the line's operation is the row's object."""
    ks = keyed(d)
    H = held_rows()
    out = {}
    for n, ls in rows_to_lines(d).items():
        got = []
        for k in ls:
            t = ks[k - 1][0].split(" ")
            m = KIND_LINE.match(t[3])
            if t[1] == "<op:CREATE-RELATIONSHIP>" and m and t[2] == "<%s>" % H[n - 1].get("object"):
                got.append((m.group(1), m.group(2)))
        out[n] = sorted(got)
    return out


def own_kinds(row):
    pk = ((row.get("payload") or {}).get("definition") or {}).get("param_kinds") if row.get("action") == "CREATE-OP" else None
    return sorted((pk or {}).items())


def false_kind_problems(d):
    """THE CHECK of A2 (iii), written apart from the driver: per held row, the pairs the candidate states that the row's own definition.param_kinds does not hold (a false fact), and the pairs it holds that the candidate does not state. -> [text]."""
    H = held_rows()
    probs = []
    for n, got in sorted(stated_kinds(d).items()):
        own = own_kinds(H[n - 1])
        for p in sorted(set(got) - set(own)):
            probs.append("held old row %d states %s of %s kind %s, its own definition holds none" % (n, p[0], H[n - 1].get("object"), p[1]))
        for p in sorted(set(own) - set(got)):
            probs.append("held old row %d: its own %s of kind %s is not stated" % (n, p[0], p[1]))
    return probs


def left_and_added(old_d, new_d):
    a, b = collections.Counter(keyed(old_d)), collections.Counter(keyed(new_d))
    return a - b, b - a


class T0Static(unittest.TestCase):
    def test_the_switch_is_default_off_here_and_the_round_list_is_ten_with_it_and_without_g_slot(self):
        self.assertIs(TG.OK_OWN_KINDS, False)
        self.assertEqual(tuple(NF.ROUND_SWITCHES), ROUND11)          # AWIG-RR1M: eleven, RR1M_CHECKS added
        self.assertEqual(len(NF.ROUND_SWITCHES), len(ROUND11))
        self.assertNotIn("TH1_SLOT", NF.ROUND_SWITCHES)
        self.assertIn("OK_OWN_KINDS", NF.ROUND_SWITCHES)
        self.assertEqual(tuple(TG.TH1_SWITCHES) + tuple(OLD9[len(TG.TH1_SWITCHES):]), OLD9)          # RR1A's nine are still the table tool's own list

    def test_a_round_block_sets_the_switch_and_leaves_g_slot_off_and_restores_after(self):
        self.assertIs(TG.OK_OWN_KINDS, False)
        with NF.round_on(True):
            self.assertIs(TG.OK_OWN_KINDS, True)
            self.assertIs(TG.TH1_SLOT, False)
        self.assertIs(TG.OK_OWN_KINDS, False)
        with self.assertRaises(RuntimeError):
            with NF.round_on(True):
                raise RuntimeError("a raise inside the round block")
        self.assertIs(TG.OK_OWN_KINDS, False)

    def test_g_slots_code_and_its_own_flag_stay_in_the_table_tool(self):
        self.assertIn(("--th1-slot", "TH1_SLOT"), TG.TH1_FLAGS)
        self.assertIn("TH1_SLOT", TG.TH1_SWITCHES)
        self.assertEqual(TG.TH1_SLOT_NAME, TG.pname("old-target"))
        self.assertEqual(TG.TH1_SLOT_EMPTY, "empty")

    def test_the_one_more_condition_names_the_rows_own_definition(self):
        self.assertEqual(TG.ok_own_kind_cond("target", "text"), ' AND payload.definition.param_kinds.target is "text"')


class T1OffUnchanged(unittest.TestCase):
    def test_the_driver_without_the_flags_writes_the_pinned_switch_off_bytes(self):
        out, res = off_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), OFF["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), OFF["pack_ns"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), OFF["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), OFF["held_ns"])
        self.assertEqual(res["red"], 0)
        out2, res2 = off_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), OFF["inline_cs"])
        self.assertEqual(res2["red"], 0)

    def test_with_the_switch_off_the_t4b_lines_hold_no_own_kind_condition_and_with_it_on_each_of_the_19_value_kind_lines_holds_one(self):
        cond = " AND payload.definition.param_kinds."
        out, _ = off_byref()
        self.assertEqual(open(os.path.join(out, "COMBINED-TABLE.txt"), encoding="utf-8").read().count(cond), 0)
        out2, _ = round_byref()
        text = open(os.path.join(out2, "COMBINED-TABLE.txt"), encoding="utf-8").read()
        self.assertEqual(text.count(cond), 19)          # the 19 (operation, input) pairs the pack's definitions declare a kind for (KINDPAIR in the reader's account)
        self.assertTrue(all(" THEN INSERT AFTER row WITH " in ln for ln in text.split("\n") if cond in ln))


class T2PackUnchanged(unittest.TestCase):
    def test_the_rounds_pack_candidates_are_the_pins_of_rr1a_and_rr1g_plus_the_21_level_lines_of_rr1e(self):
        # AWIG-RR1E re-tied the pack pins: this unit (RR1K) changes no pack byte; RR1E adds the 21 level lines (tests/test_awigos_rr1e_the_held_envelope.py pins that against the round without its switch)
        out, res = round_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), NEW_PACK["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), NEW_PACK["pack_ns"])
        out2, _ = round_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), NEW_PACK["inline_cs"])
        self.assertEqual(sha(os.path.join(out2, "candidate-names.tsv")), NEW_PACK["pack_ns"])
        self.assertNotEqual(NEW_PACK["byref_cs"], ROUND_PACK["byref_cs"])


class T3NoFalseInputKind(unittest.TestCase):
    def test_the_new_held_candidate_by_sha256_and_the_driver_is_green(self):
        out, res = round_byref()
        hd = os.path.join(out, "held")
        self.assertEqual(sha(os.path.join(hd, "candidate-founding.lines")), NEW_HELD["cs"])
        self.assertEqual(sha(os.path.join(hd, "candidate-names.tsv")), NEW_HELD["ns"])
        self.assertEqual(len(lines_of(hd)), NEW_HELD["lines"])
        self.assertEqual(len(names_of(hd)), NEW_HELD["names"])
        self.assertEqual(res["red"], 0, [n for n, ok, _l in res["checks"] if ok is False])

    def test_every_held_rows_stated_input_kinds_are_exactly_its_own(self):
        out, _ = round_byref()
        self.assertEqual(false_kind_problems(os.path.join(out, "held")), [])

    def test_the_14_rows_whose_own_definition_equals_the_twins_still_state_their_kinds_and_the_13_state_none(self):
        out, _ = round_byref()
        got = stated_kinds(os.path.join(out, "held"))
        H = held_rows()
        for n in OWN_EQUAL_ROWS:
            self.assertTrue(got[n], "held old row %d keeps its value-kind lines" % n)
            self.assertEqual(got[n], own_kinds(H[n - 1]))
        for n in KIND_LINES_BY_ROW:
            self.assertEqual(got[n], [], "held old row %d: its own definition has no param_kinds" % n)
            self.assertEqual(own_kinds(H[n - 1]), [])

    def test_plant_1_the_switch_off_on_a_copy_puts_the_17_value_kind_lines_back_and_the_check_names_them(self):
        out, _ = plant1_byref()
        probs = false_kind_problems(os.path.join(out, "held"))
        self.assertEqual(len(probs), 17, probs)
        rows = collections.Counter(int(re.match(r"held old row (\d+)", p).group(1)) for p in probs)
        self.assertEqual(dict(rows), KIND_LINES_BY_ROW)
        self.assertTrue(all("its own definition holds none" in p for p in probs))
        self.assertEqual(false_kind_problems(os.path.join(round_byref()[0], "held")), [])          # green: the same check on the unplanted candidate
        self.assertEqual(len(lines_of(os.path.join(out, "held"))), NEW_HELD["lines"] + 17)          # the plant keeps the 17 lines and still has G-SLOT out


class T4TheLinesRemoved(unittest.TestCase):
    def test_against_the_round_as_rr1g_closed_it_exactly_19_lines_leave_and_none_comes(self):
        new, _ = round_byref()
        old, _ = g_byref()
        self.assertEqual(sha(os.path.join(old, "held", "candidate-founding.lines")), G_HELD["cs"])
        left, added = left_and_added(os.path.join(old, "held"), os.path.join(new, "held"))
        self.assertEqual(sum(added.values()), 1294 + 10)          # AWIG-RR1E (re-cut 2: the signer exact, 1211 + 2): the envelope's and the levels' lines come; AWIG-RR1M: and ten more (below)
        not_rr1e = [k for k in added if not any(m in k[0] for m in RR1E_MARKS)]
        self.assertEqual(sum(added[k] for k in not_rr1e), 10)          # AWIG-RR1M: the check lines of old rows 97, 131, 272, 307 that cite the operation row's own rule (a check with no cite carries no cite link)
        self.assertTrue(all(k[0].split(" ")[2] in ("<op:REVIEW>", "<op:FILE-RENAME>") and k[0].split(" ")[4] == "<CAP-IS-LAW>" for k in not_rr1e), not_rr1e[:3])
        self.assertEqual(sum(left.values()), 19 + 10)          # AWIG-RR1M: and the same ten lines citing the pack twin's cite leave (below)
        self.assertEqual(G_HELD["lines"] - RR1K_HELD["lines"], 19)
        self.assertEqual(NEW_HELD["lines"] - RR1K_HELD["lines"], 1294)
        kinds = [k for k in left if k[0].split(" ")[1] == "<op:CREATE-RELATIONSHIP>" and KIND_LINE.match(k[0].split(" ")[3])]
        self.assertEqual(sum(left[k] for k in kinds), 17)
        rest = [k for k in left if k not in kinds]
        cite_lines = [k for k in rest if k[0].split(" ")[2] in ("<op:REVIEW>", "<op:FILE-RENAME>") and k[0].split(" ")[4] in ("<SOP>", "<FS-LAW-NAMESPACE>")]          # AWIG-RR1M: the ten lines that cited the pack twin's cite
        self.assertEqual(sum(left[k] for k in cite_lines), 10)
        rest = [k for k in rest if k not in cite_lines]
        self.assertEqual(len(rest), 2)
        self.assertTrue(all("<old-target>" in k[0] for k in rest), rest)          # G-SLOT's name birth and its declaration row

    def test_the_word_old_target_is_in_no_line_and_no_name_of_the_round_and_stays_in_the_control(self):
        new, _ = round_byref()
        old, _ = g_byref()
        self.assertNotIn("old-target", names_of(os.path.join(new, "held")).values())
        self.assertFalse([k for k in keyed(os.path.join(new, "held")) if "old-target" in k[0]])
        self.assertIn("old-target", names_of(os.path.join(old, "held")).values())

    def test_against_the_switch_off_candidate_the_47_the_12_and_these_17_leave_and_no_other(self):
        new, _ = round_byref()
        old, _ = g_byref()
        off, _ = off_byref()
        a, b, c = [os.path.join(x, "held") for x in (off, old, new)]
        lost_old, _ = left_and_added(a, b)
        lost_new, _ = left_and_added(a, c)
        self.assertEqual(sum(lost_old.values()), 50)          # AWIG-LF2: was 47 + 12 (nine of them were second births the lift no longer writes in the switch-off candidate)
        self.assertEqual(sum(lost_new.values()), 50 + 17 + 10)          # AWIG-LF2: was 47 + 12 + 17; AWIG-RR1M: and the ten lines that cited the pack twin's cite on old rows 97, 131, 272, 307
        gone_b_c = left_and_added(b, c)[0]
        in_off = collections.Counter(keyed(a))
        self.assertEqual(lost_new - lost_old, collections.Counter({k: v for k, v in gone_b_c.items() if k in in_off}))          # what leaves the switch-off candidate beyond RR1A's and RR1G's is the 17 (G-SLOT's 2 were never in it)
        self.assertEqual(sum(gone_b_c.values()) - sum((lost_new - lost_old).values()), 2)

    def test_the_times_of_the_held_lines_are_as_they_were(self):
        new, _ = round_byref()
        hd = os.path.join(new, "held")
        own = set(ls[0] for ls in rows_to_lines(hd).values())
        for k, ln in enumerate(lines_of(hd), 1):
            if k not in own:
                self.assertEqual(ln.partition("\t")[0].split(" ")[5:8], ["1A72Ui0000000"] * 3, "line %d" % k)
        self.assertEqual(len(own), HELD_ROWS)


class T5TwoRunsEqual(unittest.TestCase):
    def test_a_second_round_run_writes_the_same_bytes(self):
        out, res = round_byref()
        out2, _ = driver_run("round-byref-2", ["--round", "--by-reference", "--held-world-candidate"])
        for f in ("candidate-founding.lines", "candidate-names.tsv", os.path.join("held", "candidate-founding.lines"), os.path.join("held", "candidate-names.tsv"), os.path.join("held", "HELD-WORLD-TRANSLATED.tsv")):
            self.assertEqual(sha(os.path.join(out, f)), sha(os.path.join(out2, f)), f)

    def test_the_real_pack_and_the_held_world_are_unchanged(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)


if __name__ == "__main__":
    unittest.main()
