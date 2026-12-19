# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for one default-off switch of the new-founding driver: the literal step calls the table tool's literal-value step for the held world, so a held row whose value differs from the pack row of the same action and object is written with its own value, keyed on the value, and the pack twin's lines no longer stand on it).
# NON-GOAL: no offensive capability — these tests run the driver over scratch copies and read the files it writes. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RR1G - THE ROUND'S LITERAL STEP (tools/refound/new_founding.py, the flag --literal-step, which --round passes).

Plan sha256 f60ca6a3b8f5216085e7877e25995e45d61308eab572132d6a90ae9d6af5f71c (mtr's re-cut 1, mgr's dispatch :9040). The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.
HOST ONLY. Every expected figure is typed by hand from the unit's runs (A0-census.txt, CANDIDATES.txt, REPLACED.tsv), taken by command before this module was written (rule 16). The READERS below are written apart from the driver:
they read the candidate files (lines, names, blobs, HELD-WORLD-TRANSLATED.tsv) and the held world and the pack as files, never the driver's own books.

  T0   static: the flag is default off and --round passes it; the table tool's bands; the held world's table takes the landing lines and holds none by default
  T1   OFF IS UNCHANGED (A2 i): the driver without the flag writes the bytes the five switch-off pinning modules pin; no ledger, no G-LIT check; the held world's table is called with its four arguments
  T2   THE PACK IS UNCHANGED (A2 ii): with --round the pack's two candidates and the names file are RR1A's, by sha256; RR1A's own held candidate is written again with the step off (the control)
  T3   EACH HELD ROW ITS OWN VALUE (A2 iii): six held rows read back their own value by field from their landing lines and carry no line of the pack twin's; held old row 351 among them; the control (RR1A's candidate) is red on all six;
       the six divergences the step does not handle are listed and not built; PLANT 1 (one guard of the pack's lines removed on a copy) is red from green
  T4   ONLY THE TWIN'S LINES LEAVE (A2 iv): the 12 lines of RR1A's held candidate that leave are exactly the pack twin's blob and link lines on the six rows; 12 landing lines come; the landing ids stand in G-LIT's band;
       PLANT 2 (the landing ids moved inside a part's range) is red from green
  T5   THE RESIDUAL OF ROW 109 (a finding, never a pass): the two value-kind lines of the twin's inputs that the row's own definition lacks still stand; this step does not touch them
  T6   TWO RUNS BYTE-EQUAL and the real pack and the held world unchanged (A2 vi)

  AWIG-RR1E (the held envelope written and the levels' order carried, one switch --round passes) moved this module's round pins again, by arithmetic: the round's pack candidates gain 21 level lines (NEW_PACK), its held candidate 1211 envelope and level lines (NEW_HELD, 7176 lines);
  RR1K_HELD (5965) is the round as RR1K closed it; the controls old_byref and g_byref set RR1A's nine switches back and are unchanged.
  AWIG-RR1K (T4B's value-kind lines keyed on the held row's own definition, G-SLOT out of --round) moved this module's HELD pins and figures: the round now is 5965 lines (NEW_HELD); this step's own candidate is the round with RR1A's nine
  switches (g_byref, G_HELD, 5984 lines), the control of T4 and T5; RR1A's round is old_byref with the same nine set back (OLD9). The residual of row 109 (T5) is closed by that unit.
"""
import collections
import contextlib
import hashlib
import importlib.util
import inspect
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
RR1A = DR.pins(inline="round-inline-nine-rr1k", byref="round-nine-rr1a-step-off", held="round-nine-rr1a-step-off")          # NOTE[RR1O] RR1A's round (the literal step off): was five hash literals; read from the file
G_HELD = DR.held_pin("round-nine-rr1a")          # NOTE[RR1O] the round as AWIG-RR1G closed it: was typed cs, ns, lines, names; read from the file
RR1K_HELD = DR.held_pin("round-nine-rr1k")          # NOTE[RR1O] the round as AWIG-RR1K closed it: read from the file
NEW_HELD = DR.held_pin("round-byref")          # NOTE[RR1O] the round now: read from the file
NEW_PACK = DR.pins(inline="round-inline", byref="round-byref")          # NOTE[RR1O] the round's pack candidates now: read from the file
RR1E_MARKS = ("<observer:", "<window:build-", "<device:", "<sha256:b485dbe2", "<level-order>", "<invoker_sig.by>")          # AWIG-RR1E: the lines the envelope switch adds carry one of these in their first five pieces
OLD9 = DR.switch_list("round-nine-rr1a")          # NOTE[RR1O] RR1A's nine round switches: read from the file (was typed)
HANDLED = {25: "payload.text", 38: "payload.text", 109: "payload.definition.description", 194: "payload.text", 207: "payload.text", 351: "payload.enforced_by"}          # held old row -> the path whose own value is written
RR1M_ROWS = {97: 1, 131: 3, 272: 2, 307: 4}          # AWIG-RR1M: of the six, the four rows whose checks the band RR1M builds (G-LIT's own ledger reads the pack's table without the band and still lists them), and the lines of each that change
UNHANDLED = [66, 97, 131, 239, 272, 307]          # the divergences the step lists and does not build (a structure is another form: mtr's and archi's)
LEFT_BY_ROW = {25: 2, 38: 2, 109: 1, 194: 1, 207: 1, 351: 2}          # the lines of RR1A's held candidate that leave, by held old row (sum 9; AWIG-LF2: was 12)
LIT_IDS = ["R%d" % i for i in range(9000, 9008)]          # G-LIT's landing lines: its band starts at 9000
GUARD_BIRTH_351 = "R2196"          # the pack's line that wrote CELL-LAW's twin blob (PLANT 1 takes its guard off)
PLANT2_FIRST = 3250          # a free id of the held world's table inside H1's range in the round (R3201 to R3280)
HELD_ROWS = 388
STAND_IN = "1A72Ui0000000"
HASH_LEN = 12          # B1's blob names: blob: and the first 12 hex digits of the sha256 of the text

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
    d = tempfile.mkdtemp(prefix="awigos-rr1g-")
    SCRATCH.append(d)
    return d


NF = load("awigos_rr1g_driver_under_test", NFTOOL)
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


def driver_run(name, extra, step=None, patches=()):
    """The driver over the scratch copies, in this process (the own checks skipped: they write no byte of a candidate). step: None leaves the flag as the arguments set it; True or False sets it after parsing.
    patches: [(object, attribute, value)] set for the run and put back after it. -> (the run's folder, a small result dict); cached by name."""
    if name not in STATE["runs"]:
        out = os.path.join(STATE["dir"], name)
        a = NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", out, "--skip-own-checks"] + extra)
        if step is not None:
            a.literal_step = step
        saved = [(o, k, getattr(o, k)) for o, k, _v in patches]
        try:
            for o, k, v in patches:
                setattr(o, k, v)
            res = NF.run(a)
        finally:
            for o, k, v in saved:
                setattr(o, k, v)
        small = {"checks": res["checks"], "red": res["red"], "lit": (res["held"] or {}).get("lit") and True}
        STATE["runs"][name] = (out, small)
    return STATE["runs"][name]


def off_byref():
    return DR.run("off-byref")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def off_inline():
    return DR.run("off-inline")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def round_byref():
    return DR.run("round-byref")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def round_inline():
    return DR.run("round-inline")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def old_byref():
    """RR1A's round: --round with RR1A's nine switches (AWIG-RR1K moved the round's list) and the literal step set off after the arguments are read."""
    return DR.run("round-nine-rr1a-step-off")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def g_byref():
    """The round as AWIG-RR1G closed it: RR1A's nine switches and the literal step on (AWIG-RR1K's list not applied)."""
    return DR.run("round-nine-rr1a")          # NOTE[RR1O] the shared run of the file's configuration (one per key per tree state)


def plant1_byref():
    """PLANT 1: the guard of the pack's line that wrote CELL-LAW's twin blob (R2196) taken off, so the twin's blob is born on held old row 351 again."""
    real = TG.th1_lit_guard

    def planted(text, guards):
        g = dict((k, v) for k, v in guards.items() if k != GUARD_BIRTH_351)
        return real(text, g)
    return driver_run("plant1-byref", ["--round", "--by-reference", "--held-world-candidate"], patches=[(TG, "th1_lit_guard", planted)])


def plant2_byref():
    """PLANT 2: G-LIT's landing lines placed at R3250 and up, inside H1's range in the round (free ids of the held world's table), not in its band."""
    return driver_run("plant2-byref", ["--round", "--by-reference", "--held-world-candidate"], patches=[(TG, "TH1_LIT_FIRST", PLANT2_FIRST)])


# ---- readers, written apart from the driver -------------------------------------------------------------------------------------------------------------------------------------------------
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


def blob_text(d, ln):
    """The raw text a line's payload slot names (the slot is the sha256 of a blob file), or None."""
    pay = ln.partition("\t")[2]
    if re.fullmatch(r"sha256:[0-9a-f]{64}", pay):
        with open(os.path.join(d, "blobs", pay[7:]), encoding="utf-8") as fh:
            return fh.read()
    return None


def keyed(d):
    """Each line as (its first five pieces, its payload); every z.<id> given its name; a payload slot that is a hash is read through the blob it names."""
    names = names_of(d)
    sub = lambda t: ID.sub(lambda m: "<" + names.get(m.group(0), m.group(0)) + ">", t)
    out = []
    for ln in lines_of(d):
        head, tab, pay = ln.partition("\t")
        toks = head.split(" ")
        body = ""
        if tab:
            body = ("BLOB[" + sub(blob_text(d, ln)) + "]") if re.fullmatch(r"sha256:[0-9a-f]{64}", pay) else sub(pay)
        out.append((" ".join(sub(t) for t in toks[:5]), body))
    return out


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
    ks = keyed(d)
    return dict((n, collections.Counter(ks[k - 1] for k in ls)) for n, ls in rows_to_lines(d).items())


def held_rows():
    with open(HELD_WORLD, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def pack_rows():
    with open(PACK, encoding="utf-8") as fh:
        return [r for st in json.load(fh)["steps"] for r in st["records"]]


def at_path(row, path):
    cur = row
    for seg in path.split("."):
        cur = cur[seg]
    return cur


def twin_value(row, path):
    """The value the same path holds on the pack row of the same action and object (the first such row)."""
    tw = [r for r in pack_rows() if r.get("action") == row.get("action") and r.get("object") == row.get("object")]
    return at_path(tw[0], path)


def blob_name(text):
    return "blob:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:HASH_LEN]


def link_blobs(d, ks, n, field):
    """The blob names the links of held old row n carry for the field: lines whose object is <thing>:<field>-<blob:...>."""
    out = []
    for k in rows_to_lines(d)[n]:
        t = ks[k - 1][0].split(" ")
        m = re.match(r"^<[^<>]+>:<" + re.escape(field) + r">-<(blob:[0-9a-f]+)>$", t[2])
        if m:
            out.append(m.group(1))
    return out


def blob_births(d, ln_list, name):
    """The raw texts of the lines (of the given 1-based numbers) that birth the blob `name`."""
    ks, lines = keyed(d), lines_of(d)
    out = []
    for k in ln_list:
        t = ks[k - 1][0].split(" ")
        if t[1] == "<CREATE-INFO>" and t[2].startswith("<" + name + ">:sha256:"):
            out.append(blob_text(d, lines[k - 1]))
    return out


def read_back(d, n, path):
    """The value of held old row n's path READ BACK by its field from the row's lines: the one link to a blob (target field = the path without payload.), then the blob's raw text, read THROUGH the link from the one
    birth of that blob wherever the candidate holds it (AWIG-LF2: a blob is born once, so a row whose value equals an earlier row's carries the link and not a second birth). -> the text, or None when the row holds
    not exactly one link or the link's blob is not born exactly once in the candidate."""
    field = path[len("payload."):] if path.startswith("payload.") else path
    ks = keyed(d)
    links = link_blobs(d, ks, n, field)
    if len(links) != 1:
        return None
    texts = blob_births(d, range(1, len(ks) + 1), links[0])          # AWIG-LF2: every line of the candidate (was: the row's own lines)
    return texts[0] if len(texts) == 1 else None


def twin_lines_on(d, n, path, twin_text):
    """The numbers of the lines of held old row n that carry the pack twin's value: a link to the twin's blob, or a line that births a blob holding the twin's text."""
    ks, lines = keyed(d), lines_of(d)
    field = path[len("payload."):] if path.startswith("payload.") else path
    tb = blob_name(twin_text)
    out = []
    for k in rows_to_lines(d)[n]:
        t = ks[k - 1][0].split(" ")
        m = re.match(r"^<[^<>]+>:<" + re.escape(field) + r">-<(blob:[0-9a-f]+)>$", t[2])
        if (m and m.group(1) == tb) or (t[1] == "<CREATE-INFO>" and blob_text(d, lines[k - 1]) == twin_text):
            out.append(k)
    return out


def own_value_problems(d, rows=None):
    """THE CHECK of A2 (iii), written apart from the driver: for each handled held row, its path reads back its OWN value from its lines and no line of the row carries the pack twin's value. -> [text]."""
    H = held_rows()
    probs = []
    for n, path in sorted((rows or HANDLED).items()):
        own, twin = at_path(H[n - 1], path), twin_value(H[n - 1], path)
        got = read_back(d, n, path)
        if got != own:
            probs.append("held old row %d %s reads back %r, its own value is %r" % (n, path, (got or "")[:40], own[:40]))
        st = twin_lines_on(d, n, path, twin)
        if st:
            probs.append("held old row %d %s: the pack twin's value stands on lines %s" % (n, path, st))
    return probs


def left_and_added(old_d, new_d):
    a, b = collections.Counter(keyed(old_d)), collections.Counter(keyed(new_d))
    return a - b, b - a


def by_row_of(old_d, new_d, left):
    co, cn = row_counters(old_d), row_counters(new_d)
    out = collections.defaultdict(int)
    for key, c in left.items():
        rest = c
        for n in sorted(co):
            d = co[n][key] - cn.get(n, collections.Counter())[key]
            if d > 0 and rest > 0:
                t = min(d, rest)
                out[n] += t
                rest -= t
        if rest:
            out[None] += rest
    return dict(out)


def time_pieces(ln):
    return ln.partition("\t")[0].split(" ")[5:8]


def ledger_rows(d):
    """The held rows the ledger the driver wrote lists as HANDLED (landing lines) and UNHANDLED, read as a file: ([rows], [rows])."""
    with open(os.path.join(d, "held", "LIT-LEDGER.txt"), encoding="utf-8") as fh:
        text = fh.read().split("\n")
    sect, h, u = None, [], []
    for ln in text:
        if ln.startswith("HANDLED ("):
            sect = "h"
        elif ln.startswith("HANDLED BY THE PARTS"):
            sect = "s"
        elif ln.startswith("UNHANDLED ("):
            sect = "u"
        else:
            c = [x.strip() for x in ln.split(" | ")]
            if len(c) >= 5 and c[0].isdigit():
                (h if sect == "h" else u if sect == "u" else []).append(int(c[0]))
    return h, u


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_and_round_passes_it(self):
        base = ["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o"]
        a = NF.parse_args(base)
        self.assertFalse(a.literal_step)
        self.assertFalse(a.round)
        self.assertTrue(NF.parse_args(base + ["--round"]).literal_step)
        self.assertTrue(NF.parse_args(base + ["--literal-step"]).literal_step)
        self.assertFalse(NF.parse_args(base + ["--literal-step"]).round)

    def test_the_held_worlds_table_holds_no_landing_line_unless_it_is_given_some(self):
        self.assertEqual(inspect.signature(NF.held_world_table).parameters["lit_lines"].default, ())

    def test_the_bands_of_the_table_tool(self):
        self.assertEqual((TG.TH1_LIT_FIRST, TG.TH1B_LANDING_FIRST, TG.NB1_FIRST), (9000, 9400, 9800))
        for p in ("TH1_LANDING", "TH1_BY_VALUE"):
            self.assertIs(getattr(TG, p), False, "default off at import: " + p)


class T1OffUnchanged(unittest.TestCase):
    def test_the_driver_without_the_flags_writes_the_pinned_switch_off_bytes(self):
        out, res = off_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), OFF["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), OFF["pack_ns"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), OFF["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), OFF["held_ns"])
        self.assertEqual(res["red"], 0)
        self.assertIsNone(res["lit"] or None)
        self.assertFalse(os.path.exists(os.path.join(out, "held", "LIT-LEDGER.txt")))
        self.assertFalse([n for n, _ok, _l in res["checks"] if n.startswith("(G-LIT)")])
        out2, res2 = off_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), OFF["inline_cs"])
        self.assertEqual(res2["red"], 0)
        self.assertEqual([res["switches_after"][k] for k in NF.ROUND_SWITCHES], [False] * len(NF.ROUND_SWITCHES))          # NOTE[RR1O] read where the run was made; the count is the list's own

    def test_with_the_step_off_the_held_worlds_table_is_called_with_its_four_arguments(self):
        # AWIG-NB1's module replaces held_world_table by a function of four positional arguments; the step off must call it as it always was (found by that module's red at this unit's first run)
        calls = []
        real = NF.held_world_table

        def spy(ctx, a_, out_, ptxt):
            calls.append(4)
            return real(ctx, a_, out_, ptxt)
        out, res = driver_run("off-spy", ["--by-reference", "--held-world-candidate"], patches=[(NF, "held_world_table", spy)])
        self.assertEqual(calls, [4])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), OFF["held_cs"])
        self.assertIs(NF.held_world_table, real)


class T2PackUnchanged(unittest.TestCase):
    def test_the_rounds_pack_candidates_are_rr1as_plus_the_21_level_lines_by_sha256(self):
        # AWIG-RR1E: the round's pack candidates are RR1A's (the literal step changes none) and the 21 level lines of RR1E_ENVELOPE; the control old_byref below is RR1A's, unchanged
        out, res = round_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), NEW_PACK["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), NEW_PACK["pack_ns"])
        out2, _ = round_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), NEW_PACK["inline_cs"])
        self.assertEqual(sha(os.path.join(out2, "candidate-names.tsv")), NEW_PACK["pack_ns"])
        self.assertNotEqual(NEW_PACK["byref_cs"], RR1A["byref_cs"])

    def test_the_control_with_the_step_off_is_rr1as_held_candidate(self):
        out, res = old_byref()
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), RR1A["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), RR1A["held_ns"])
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), RR1A["byref_cs"])
        self.assertFalse(os.path.exists(os.path.join(out, "held", "LIT-LEDGER.txt")))
        self.assertFalse([n for n, _ok, _l in res["checks"] if n.startswith("(G-LIT)")])


class T3EachHeldRowItsOwnValue(unittest.TestCase):
    def test_the_new_held_candidate_by_sha256_and_the_driver_is_green(self):
        out, res = round_byref()
        hd = os.path.join(out, "held")
        self.assertEqual(sha(os.path.join(hd, "candidate-founding.lines")), NEW_HELD["cs"])
        self.assertEqual(sha(os.path.join(hd, "candidate-names.tsv")), NEW_HELD["ns"])
        self.assertEqual(len(lines_of(hd)), NEW_HELD["lines"])
        self.assertEqual(len(names_of(hd)), NEW_HELD["names"])
        self.assertNotEqual(NEW_HELD["cs"], RR1A["held_cs"])
        self.assertEqual(res["red"], 0, [n for n, ok, _l in res["checks"] if ok is False])
        g = [(n, ok) for n, ok, _l in res["checks"] if n.startswith("(G-LIT)")]
        self.assertEqual(len(g), 5)          # the four checks of the step and the band check of the driver
        self.assertTrue(all(ok is True for _n, ok in g), g)

    def test_the_round_as_this_step_closed_it_is_pinned_and_the_rounds_now_is_19_lines_fewer(self):
        # AWIG-RR1K: this step's own held candidate is the round with RR1A's nine switches (the control g_byref); the round now is RR1K's
        out, res = g_byref()
        hd = os.path.join(out, "held")
        self.assertEqual(sha(os.path.join(hd, "candidate-founding.lines")), G_HELD["cs"])
        self.assertEqual(sha(os.path.join(hd, "candidate-names.tsv")), G_HELD["ns"])
        self.assertEqual(len(lines_of(hd)), G_HELD["lines"])
        self.assertEqual(len(names_of(hd)), G_HELD["names"])
        self.assertEqual(G_HELD["lines"] - RR1K_HELD["lines"], 19)          # 17 value-kind lines and G-SLOT's 2 (RR1K's round)
        self.assertEqual(NEW_HELD["lines"] - RR1K_HELD["lines"], 1294)          # AWIG-RR1E: the envelope and the level lines

    def test_the_ledger_lists_six_rows_handled_and_six_unhandled(self):
        out, _ = round_byref()
        h, u = ledger_rows(out)
        self.assertEqual(sorted(h), sorted(HANDLED))
        self.assertEqual(sorted(u), UNHANDLED)

    def test_each_handled_held_row_reads_back_its_own_value_and_holds_no_line_of_the_twins(self):
        out, _ = round_byref()
        hd = os.path.join(out, "held")
        self.assertEqual(own_value_problems(hd), [])
        H = held_rows()
        v351 = at_path(H[350], "payload.enforced_by")
        self.assertEqual(read_back(hd, 351, "payload.enforced_by"), v351)          # held old row 351 (CELL-LAW), by its field
        self.assertNotEqual(v351, twin_value(H[350], "payload.enforced_by"))
        for n, path in HANDLED.items():
            self.assertNotEqual(at_path(H[n - 1], path), twin_value(H[n - 1], path), "the divergence is real: held old row %d" % n)

    def test_the_control_rr1as_candidate_is_red_on_all_six_rows(self):
        out, _ = old_byref()
        probs = own_value_problems(os.path.join(out, "held"))
        self.assertEqual(sorted(set(int(re.match(r"held old row (\d+)", p).group(1)) for p in probs)), sorted(HANDLED))

    def test_the_unhandled_rows_are_not_built_their_lines_are_rr1as(self):
        new, _ = round_byref()
        old, _ = old_byref()
        cn, co = row_counters(os.path.join(new, "held")), row_counters(os.path.join(old, "held"))
        for n in UNHANDLED:
            mine = collections.Counter(dict((k, v) for k, v in cn[n].items() if not any(m in k[0] for m in RR1E_MARKS)))          # AWIG-RR1E: the envelope links and the level rows come to every row; the step builds none of the row's value
            if n in RR1M_ROWS:          # AWIG-RR1M: built by the band of RR1M: the lines that cited the pack twin's cite are the same lines citing the operation row's own rule, and nothing else of the row differs
                gone, came = co[n] - mine, mine - co[n]
                self.assertEqual((sum(gone.values()), sum(came.values())), (RR1M_ROWS[n], RR1M_ROWS[n]), "held old row %d" % n)
                self.assertTrue(all(k[0].split(" ")[4] in ("<SOP>", "<FS-LAW-NAMESPACE>") for k in gone), list(gone))
                self.assertTrue(all(k[0].split(" ")[4] == "<CAP-IS-LAW>" for k in came), list(came))
                continue
            self.assertEqual(mine, co[n], "held old row %d: not built here" % n)

    def test_plant_1_a_guard_taken_off_a_copy_puts_the_twin_back_on_the_row_and_the_check_names_it(self):
        out, res = plant1_byref()
        probs = own_value_problems(os.path.join(out, "held"))
        self.assertTrue(probs)
        self.assertEqual(sorted(set(int(re.match(r"held old row (\d+)", p).group(1)) for p in probs)), [351])
        self.assertTrue([p for p in probs if "the pack twin's value stands" in p])
        self.assertEqual(own_value_problems(os.path.join(round_byref()[0], "held")), [])          # green: the same check on the unplanted candidate


class T4OnlyTheTwinsLinesLeave(unittest.TestCase):
    def test_the_twelve_lines_that_leave_rr1as_candidate_are_the_twins_blob_and_link_lines(self):
        new, _ = g_byref()
        old, _ = old_byref()
        left, added = left_and_added(os.path.join(old, "held"), os.path.join(new, "held"))
        self.assertEqual(sum(left.values()), 9)          # AWIG-LF2: was 12
        self.assertEqual(by_row_of(os.path.join(old, "held"), os.path.join(new, "held"), left), LEFT_BY_ROW)
        H = held_rows()
        for key in left:
            t = key[0].split(" ")
            twin_blob = [blob_name(twin_value(H[n - 1], p)) for n, p in HANDLED.items()]
            is_link = any(t[2].endswith("-<%s>" % b) for b in twin_blob)
            is_birth = t[1] == "<CREATE-INFO>" and any(t[2].startswith("<%s>:sha256:" % b) for b in twin_blob)
            self.assertTrue(is_link or is_birth, "a line that leaves and is not a pack twin's blob or link: %s" % (key,))
        self.assertEqual(sum(added.values()), 10)          # AWIG-LF2: was 12 (the own-value blobs of held rows 194 and 207 equal those of rows 25 and 38: born once)
        self.assertEqual(len(lines_of(os.path.join(new, "held"))), len(lines_of(os.path.join(old, "held"))) + 1)          # AWIG-LF2: was equal (12 left, 12 came)

    def test_against_the_switch_off_candidate_the_47_of_rr1a_and_these_12_leave_and_no_other(self):
        new, _ = g_byref()
        old, _ = old_byref()
        off, _ = off_byref()
        a, b, c = [os.path.join(x, "held") for x in (off, old, new)]
        lost_old, _ = left_and_added(a, b)
        lost_new, _ = left_and_added(a, c)
        self.assertEqual(sum(lost_old.values()), 41)          # AWIG-LF2: was 47 (six of them were second births the lift no longer writes in the switch-off candidate)
        self.assertEqual(sum(lost_new.values()), 41 + 9)          # AWIG-LF2: was 47 + 12
        self.assertEqual(lost_new - lost_old, left_and_added(b, c)[0])

    def test_the_landing_lines_stand_in_g_lits_band_and_inside_no_part(self):
        out, res = round_byref()
        text = open(os.path.join(out, "held", "LIT-LEDGER.txt"), encoding="utf-8").read()
        for lid in LIT_IDS[1::2]:
            self.assertIn(lid, text)          # the landing links, named by the ledger
        band = [(n, ok, ls) for n, ok, ls in res["checks"] if n.startswith("(G-LIT) THE LANDING LINES STAND IN THEIR OWN BAND")]
        self.assertEqual(len(band), 1)
        self.assertIs(band[0][1], True)
        self.assertIn("R9000 to R9007", band[0][2][0])

    def test_plant_2_the_landing_ids_moved_inside_a_part_are_named_and_red(self):
        out, res = plant2_byref()
        band = [(n, ok, ls) for n, ok, ls in res["checks"] if n.startswith("(G-LIT) THE LANDING LINES STAND IN THEIR OWN BAND")]
        self.assertEqual(len(band), 1)
        self.assertIs(band[0][1], False)
        self.assertTrue([x for x in band[0][2] if x.startswith("RED  R3250 lies inside the range of H1")], band[0][2])
        self.assertGreaterEqual(res["red"], 1)
        self.assertEqual(len([x for x in band[0][2] if x.startswith("RED  R32")]), 8, "all eight landing ids are named")
        green = [(n, ok) for n, ok, _l in round_byref()[1]["checks"] if n.startswith("(G-LIT) THE LANDING LINES STAND IN THEIR OWN BAND")]
        self.assertEqual(green and green[0][1], True)          # green: the same check on the unplanted run
        # what the lift does with them is a FINDING, not asserted red: lift.py keeps a line whose id falls in a part's range, so no line of RR1A's candidate is lost by this plant; the band check is what names it


class T5ResidualOfRow109(unittest.TestCase):
    def test_the_two_value_kind_lines_of_the_twins_inputs_stood_after_this_step_and_leave_with_the_rounds_now(self):
        # a FINDING of this step (RESIDUAL-TWIN-VALUE-recut3.txt of RR1A), closed by AWIG-RR1K: the lines stand in RR1A's round and in the round as this step closed it, and not in the round now
        new, _ = round_byref()
        old, _ = old_byref()

        def resid(d):
            out = []
            for (head, _b) in row_counters(d)[109]:
                t = head.split(" ")
                if t[1] == "<op:CREATE-RELATIONSHIP>" and t[2] == "<op:VERIFY-ACCOUNT>" and t[3] in ("<target>:<value-kind>-<text>", "<evidence_kind>:<value-kind>-<text>"):
                    out.append(t[3])
            return sorted(out)
        want = ["<evidence_kind>:<value-kind>-<text>", "<target>:<value-kind>-<text>"]
        self.assertEqual(resid(os.path.join(old, "held")), want)
        self.assertEqual(resid(os.path.join(g_byref()[0], "held")), want)          # the round as this step closed it
        self.assertEqual(resid(os.path.join(new, "held")), [])          # AWIG-RR1K: the round now writes no value-kind line the row's own definition lacks (tests/test_awigos_rr1k_the_false_facts_removed.py)
        H = held_rows()
        self.assertEqual(H[108]["payload"]["definition"]["payload_from"], ["account", "evidence_hash"])          # the row's own inputs: two, where the twin declares four

    def test_the_times_of_the_held_lines_are_as_they_were(self):
        new, _ = round_byref()
        hd = os.path.join(new, "held")
        own = set(ls[0] for ls in rows_to_lines(hd).values())
        for k, ln in enumerate(lines_of(hd), 1):
            if k not in own:
                self.assertEqual(time_pieces(ln), [STAND_IN] * 3, "line %d" % k)
        self.assertEqual(len(own), HELD_ROWS)


class T6TwoRunsEqual(unittest.TestCase):
    def test_a_second_round_run_writes_the_same_bytes_and_the_driver_reports_two_runs_equal(self):
        out, res = round_byref()
        out2, _ = driver_run("round-byref-2", ["--round", "--by-reference", "--held-world-candidate"])
        for f in ("candidate-founding.lines", "candidate-names.tsv", os.path.join("held", "candidate-founding.lines"), os.path.join("held", "candidate-names.tsv"), os.path.join("held", "LIT-LEDGER.txt")):
            self.assertEqual(sha(os.path.join(out, f)), sha(os.path.join(out2, f)), f)
        two = [x for n, ok, ls in res["checks"] if n.startswith("(v) TWO RUNS") for x in ls]
        self.assertTrue(two and two[0].startswith("PASS"), two)

    def test_the_real_pack_and_the_held_world_are_unchanged(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)


if __name__ == "__main__":
    unittest.main()
