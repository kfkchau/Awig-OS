# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for one default-off switch of the table tool, passed by the new-founding driver's round flag: the held world's four old operation rows whose checks the pack twin's lines would write with a cite the old rows never made are written with their own checks, whole, and the pack twin's check lines hold on no held row).
# NON-GOAL: no offensive capability — these tests run the driver over scratch copies and read the files it writes. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-RR1M - THE HELD ROWS' OWN CHECKS (tools/refound/table_gen.py, the switch RR1M_CHECKS, which --round passes through tools/refound/new_founding.py's round list).

Plan sha256 c35afd6470ddb94fa8d026feb3d97859a2063a77f52f1f87936723197b2209a4 (mtr's cut after the census, archi :9139). The binding read for tests/suite_classes.py is the driver's path: tools/refound/new_founding.py.
HOST ONLY. Every expected figure is typed by hand from the unit's runs (A0-census.txt, CANDIDATES.txt, CHECKS-READ-BACK.tsv, LINES-CHANGED.tsv), taken by command before this module was written (rule 16). The READERS below are written apart from the
tool: they read the translation's own output rows and the candidate files as data, never the tool's own books (the check read-back is written here, not taken from table_gen.th1_struct_read).

  T0   static: the switch is default off and --round passes it; the band's ids stand above every part and in their own band; the owed set is the four old rows (97, 131, 272, 307) and not old row 87 (op:SHM-GRANT: the pack's lines write it as the row states it)
  T1   THE PREMISE (A0): the four held rows' checks (kind and cite) and their pack twins' read from the world file and the pack, typed here
  T2   EACH ROW ITS OWN CHECKS (A2 i): the checks of each of the four rows read back from its own lines equal the held world's value, field for field, the absent cite absent; the control (the round with the switch off) is red on all four and names the cite it gains;
       PLANT 1 (the pack twin's cite restored for one row on a copy of the table) and PLANT 2 (the pack's lines unguarded on a copy) are red from green
  T3   ONLY THESE LINES MOVE (A2 ii): every switch off writes the pinned bytes; with --round the pack candidates are the round's, the held candidate differs from the round without the switch ONLY in the check rows of the four operation rows; the ten lines that read a cite differ in the rule-cited slot alone
  T4   THE BAND (plan stop (d)): R9950 to R9983, 34 lines, none inside a part's range, each holding on exactly the one held row it is written for; PLANT 3 (one id moved inside a part's range) is red from green
  T5   TWO RUNS BYTE-EQUAL and the real pack and the held world unchanged
"""
import collections
import contextlib
import difflib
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
ROUND_PACK = DR.pins(inline="round-inline", byref="round-byref")          # NOTE[RR1O] the round's pack candidates: read from the file
BASE_HELD = DR.held_pin("round-byref-ten-rr1e")          # NOTE[RR1O] the round's held candidate with the switch out of the list (the control): read from the file
NEW_HELD = DR.held_pin("round-byref")          # NOTE[RR1O] the round now: read from the file
OWED = [97, 131, 272, 307]          # the held old rows whose checks the pack twin's lines would write with a cite the old rows never made
REVIEW_ROWS, RENAME_ROWS = [97, 272], [131, 307]
HELD_KINDS = {97: [("sop", None)], 272: [("sop", None)],
              131: [("binding", "FS-LAW-NAMESPACE"), ("contains", "FS-LAW-NAMESPACE"), ("binding", None)], 307: [("binding", "FS-LAW-NAMESPACE"), ("contains", "FS-LAW-NAMESPACE"), ("binding", None)]}          # (kind, cite or None) of each check, in the list's order
TWIN_KINDS = {"op:REVIEW": [("sop", "SOP")], "op:FILE-RENAME": [("binding", "FS-LAW-NAMESPACE"), ("contains", "FS-LAW-NAMESPACE"), ("binding", "FS-LAW-NAMESPACE")]}          # the pack's CREATE-OP rows' checks
BAND_FIRST, BAND_LAST, BAND_LINES = 9950, 9983, 34
DIFF_COUNTS = {"base_only": 22, "new_only": 22, "multiset_removed": 10, "multiset_added": 10, "common_order": None}          # NOTE[IV-A] common_order was typed 7019; it is the held candidate's lines less the lines that differ, so it is READ now (see the test): the lines figure comes from the figures file          # the decoded comparison of the held candidate with the control: A2 (ii)
OP_RULE = "CAP-IS-LAW"          # the four operation rows' own rule cited
ID = re.compile(r"z\.[0-9A-Za-z]+")

SCRATCH = []
STATE = {}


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
    d = tempfile.mkdtemp(prefix="awigos-rr1m-")
    SCRATCH.append(d)
    return d


NF = load("awigos_rr1m_driver_under_test", NFTOOL)
TG = NF.tg
L = NF.L


def setUpModule():
    d = scratch()
    held, pack, stream = os.path.join(d, "held-copy.jsonl"), os.path.join(d, "pack-copy.json"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(PACK, pack)
    shutil.copyfile(STREAM, stream)
    assert sha(pack) == PACK_SHA, "the scratch copy is not the founding pack"
    assert md5(held) == HELD_MD5, "the scratch copy is not the held world"
    STATE.update(dir=d, pack=pack, held=held, stream=stream, runs={}, caps={})


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def driver_run(name, extra, patches=()):
    """The driver over the scratch copies, in this process (the own checks skipped: they write no byte of a candidate); the held world's translation (tg.h1_run named 'held') is captured: the document it was given, the table, the trail and the output document.
    patches: [(object, attribute, value)] set for the run and put back after it. -> (the run's folder, a small result dict); cached by name."""
    if name not in STATE["runs"]:
        out = os.path.join(STATE["dir"], name)
        a = NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", out, "--skip-own-checks"] + extra)
        real = TG.h1_run

        def spy(doc, table, outdir, label, *args, **kw):
            res = real(doc, table, outdir, label, *args, **kw)
            if label == "held":
                STATE["caps"][name] = {"doc": doc, "table": table, "trail": res[1], "out": res[2]}
            return res
        allp = [(TG, "h1_run", spy)] + list(patches)
        saved = [(o, k, getattr(o, k)) for o, k, _v in allp]
        try:
            for o, k, v in allp:
                setattr(o, k, v)
            res = NF.run(a)
        finally:
            for o, k, v in saved:
                setattr(o, k, v)
        STATE["runs"][name] = (out, {"checks": res["checks"], "red": res["red"]})
    return STATE["runs"][name]


def off_byref():
    return driver_run("off-byref", ["--by-reference", "--held-world-candidate"])


def off_inline():
    return driver_run("off-inline", [])


def round_inline():
    return driver_run("round-inline", ["--round"])


def round_byref():
    return driver_run("round-byref", ["--round", "--by-reference", "--held-world-candidate"])


def round_byref_again():
    return driver_run("round-byref-2", ["--round", "--by-reference", "--held-world-candidate"])


def control_byref():
    """The round with RR1M's switch taken out of the round's list (the control: the tree before this unit)."""
    return driver_run("control-byref", ["--round", "--by-reference", "--held-world-candidate"], patches=[(NF, "ROUND_SWITCHES", tuple(k for k in NF.ROUND_SWITCHES if k != "RR1M_CHECKS"))])


# ---- readers, written apart from the tool -------------------------------------------------------------------------------------------------------------------------------------------------------------
def held_rows():
    with open(HELD_WORLD, encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh if ln.strip()]


def pack_rows():
    with open(PACK, encoding="utf-8") as fh:
        doc = json.load(fh)
    return TG.all_rows(doc)


def lines_of(d):
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8") as fh:
        return fh.read().split("\n")[:-1]


def names_of(d):
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8") as fh:
        return dict(ln.split("\t", 1) for ln in fh.read().split("\n")[:-1])


def decoded(d):
    names = names_of(d)
    return [ID.sub(lambda m: "<" + names.get(m.group(0), m.group(0)) + ">", ln) for ln in lines_of(d)]


def read_back(rows_out, trail, h, op_row):
    """The checks of held old row h read back from the rows the translation inserted for it (the trail's insert records of that old row) and from nothing else: a check is a 'declare-check' row whose object is the operation, its kind the target after 'check:', its cite the row's
    rule cited unless that is the operation row's own (no cite link); its keys are the 'parameter' rows whose object is the instance (a reference reads as the name after 'param:', a blob as its content, a dotted key as a nested part). -> (the checks list, the declare-check rows)."""
    blk = [rows_out[r["new_row"] - 1] for r in trail[1:] if r["kind"] == "insert" and r["old_row"] == h]
    blobs = dict((x["object"], (x.get("payload") or {}).get("content")) for x in blk if x.get("action") == "found-blob")
    inst, out, decl = {}, [], []
    for x in blk:
        if x.get("action") == "declare-check" and x.get("object") == op_row["object"]:
            c = {"check": x["target"][len("check:"):]}
            if x.get("rule_cited") != op_row.get("rule_cited"):
                c["cite"] = x["rule_cited"]
            inst[x["payload"]["instance"]] = c
            out.append(c)
            decl.append(x)
    for x in blk:
        if x.get("action") == "parameter" and x.get("object") in inst and str(x.get("target", "")).startswith("check-key:"):
            c, key, v = inst[x["object"]], x["target"][len("check-key:"):], x["payload"]["value"]
            if isinstance(v, str) and v.startswith("blob:"):
                v = blobs.get(v, v)
            elif isinstance(v, str) and v.startswith("param:"):
                v = v[len("param:"):]
            if "." in key:
                a_, s_ = key.split(".", 1)
                c.setdefault(a_, {})[s_] = v
            else:
                c[key] = v
    return out, decl


def all_read_back(cap):
    rows = held_rows()
    rows_out = TG.all_rows(cap["out"])
    res = {}
    for h in OWED:
        res[h] = read_back(rows_out, cap["trail"], h, rows[h - 1])
    return res


def mismatches(cap):
    """The rows whose read-back checks differ from the held world's value, with the cites each gains or loses. -> {h: [what]}."""
    rows = held_rows()
    bad = {}
    for h, (got, _decl) in all_read_back(cap).items():
        want = rows[h - 1]["payload"]["definition"]["checks"]
        if got != want:
            why = []
            if len(got) != len(want):
                why.append("%d checks read back, the held row has %d" % (len(got), len(want)))
            for i, (g, w) in enumerate(zip(got, want)):
                if g != w:
                    gain = {k: g[k] for k in g if k not in w or g[k] != w[k]}
                    lose = {k: w[k] for k in w if k not in g}
                    why.append("check %d: gains %s, loses %s" % (i, json.dumps(gain, sort_keys=True), json.dumps(lose, sort_keys=True)))
            bad[h] = why
    return bad


def part_ranges():
    rs = [(a, b, n) for a, b, n in L.CHAIN_PARTS]
    for v in L.SECTION_PARTS.values():
        rs += [(a, b, n) for a, b, n in v]
    return rs


def inside_a_part(ids):
    return sorted((x, n) for x in ids for lo, hi, n in part_ranges() if lo <= x <= hi)


def band_ids(table_text):
    """The ids of THIS band: from BAND_FIRST up to (not including) the first id of the band of BUILD 3B (part O1, TG.O1F_FIRST), which stands above it and is read apart by band_ids_3b."""
    return sorted(int(m.group(1)) for ln in table_text.split("\n") for m in [re.match(r"R(\d+) ", ln)] if m and BAND_FIRST <= int(m.group(1)) < TG.O1F_FIRST)


def band_ids_3b(table_text):
    return sorted(int(m.group(1)) for ln in table_text.split("\n") for m in [re.match(r"R(\d+) ", ln)] if m and TG.O1F_FIRST <= int(m.group(1)) < TG.B5B1_FIRST)          # BUILD 3B's band alone: BUILD 5B-1's band stands from TG.B5B1_FIRST


def band_ids_5b1(table_text):
    return sorted(int(m.group(1)) for ln in table_text.split("\n") for m in [re.match(r"R(\d+) ", ln)] if m and int(m.group(1)) >= TG.B5B1_FIRST)


def diff_decoded(base_dir, new_dir):
    b, n = decoded(base_dir), decoded(new_dir)
    cb, cn = collections.Counter(b), collections.Counter(n)
    removed, added = cb - cn, cn - cb
    sm = difflib.SequenceMatcher(None, b, n, autojunk=False)
    base_only, new_only, equal = [], [], 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            equal += i2 - i1
        else:
            base_only += b[i1:i2]
            new_only += n[j1:j2]
    return {"base_only": base_only, "new_only": new_only, "removed": removed, "added": added, "common": equal}


# ================================================================================================ the tests
class T0Static(unittest.TestCase):
    def test_the_switch_is_default_off_and_the_round_passes_it(self):
        self.assertIs(TG.RR1M_CHECKS, False)
        self.assertIn("RR1M_CHECKS", NF.ROUND_SWITCHES)
        self.assertEqual(len(NF.ROUND_SWITCHES), len(DR.switch_list("round-byref")))
        self.assertEqual(TG.RR1M_FLAGS, (("--rr1m-checks", "RR1M_CHECKS"),))
        with NF.round_on(True):
            self.assertIs(TG.RR1M_CHECKS, True)
        self.assertIs(TG.RR1M_CHECKS, False)

    def test_the_band_stands_above_every_other_band_and_inside_no_part(self):
        self.assertGreater(TG.RR1M_FIRST, TG.RR1E_FIRST)
        self.assertGreater(TG.RR1M_FIRST, TG.NB1_FIRST)
        self.assertGreater(TG.RR1M_FIRST, TG.TH1B_LANDING_FIRST)
        self.assertGreater(TG.RR1M_FIRST, TG.TH1_LIT_FIRST)
        self.assertEqual(TG.RR1M_FIRST, BAND_FIRST)
        self.assertEqual(inside_a_part(range(BAND_FIRST, BAND_LAST + 1)), [])

    def test_the_owed_set_is_the_four_rows_and_not_old_row_87(self):
        owned = TG.rr1m_owned(held_rows(), pack_rows(), TG.app_by_field_of(self._appendix()))
        self.assertEqual([i + 1 for i in owned], OWED)
        self.assertEqual(list(TG.RR1M_OWED), OWED)
        self.assertEqual(held_rows()[86]["object"], "op:SHM-GRANT")          # the control: a held row with fewer checks than its twin, written by the pack's lines as it states it

    @staticmethod
    def _appendix():
        return NF.Context(NF.parse_args(["--pack", STATE["pack"], "--held-world", STATE["held"], "--obs-stream", STATE["stream"], "--out", os.path.join(STATE["dir"], "ctx"), "--skip-own-checks"])).app_rows


class T1Premise(unittest.TestCase):
    def test_the_four_held_rows_checks_and_their_twins(self):
        rows = held_rows()
        for h in OWED:
            got = [(c["check"], c.get("cite")) for c in rows[h - 1]["payload"]["definition"]["checks"]]
            self.assertEqual(got, HELD_KINDS[h], "old row %d" % h)
            self.assertEqual(rows[h - 1]["rule_cited"], OP_RULE)
        twins = collections.defaultdict(list)
        for r in pack_rows():
            if r.get("action") == "CREATE-OP" and r["object"] in TWIN_KINDS:
                twins[r["object"]].append([(c["check"], c.get("cite")) for c in r["payload"]["definition"]["checks"]])
        for obj, want in TWIN_KINDS.items():
            self.assertEqual(twins[obj], [want], obj)
        self.assertEqual([h for h in OWED if "cite" in rows[h - 1]["payload"]["definition"]["checks"][-1]], [])          # the check without a cite is the last of each list


class T2EachRowItsOwnChecks(unittest.TestCase):
    def test_the_checks_of_each_row_read_back_equal_to_the_held_value_field_for_field(self):
        out, res = round_byref()
        self.assertEqual(res["red"], 0, [n for n, ok, _l in res["checks"] if ok is False])
        cap = STATE["caps"]["round-byref"]
        rows = held_rows()
        for h, (got, decl) in all_read_back(cap).items():
            want = rows[h - 1]["payload"]["definition"]["checks"]
            self.assertEqual(got, want, "old row %d" % h)
            self.assertEqual(len(decl), len(want))                    # no pack twin's instance beside the row's own: one instance row per check
            self.assertEqual(len(set(x["payload"]["instance"] for x in decl)), len(want))
            for x, w in zip(decl, want):
                if "cite" in w:
                    self.assertEqual(x["rule_cited"], w["cite"])
                else:
                    self.assertEqual(x["rule_cited"], rows[h - 1]["rule_cited"], "a check with no cite carries no cite link: old row %d" % h)
        self.assertEqual(mismatches(cap), {})

    def test_the_control_without_the_switch_is_red_on_all_four_and_names_the_cite_it_gains(self):
        out, res = control_byref()
        bad = mismatches(STATE["caps"]["control-byref"])
        self.assertEqual(sorted(bad), OWED)
        self.assertIn('"cite": "SOP"', " ".join(bad[97]))
        self.assertIn('"cite": "SOP"', " ".join(bad[272]))
        self.assertIn('"cite": "FS-LAW-NAMESPACE"', " ".join(bad[131]))
        self.assertIn('"cite": "FS-LAW-NAMESPACE"', " ".join(bad[307]))
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), BASE_HELD["cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), BASE_HELD["ns"])

    def _translate(self, table):
        cap = STATE["caps"]["round-byref"]
        d = scratch()
        with NF.round_on(True), NF.switches(True):
            res = TG.h1_run(cap["doc"], table, d, "plant")
        return {"doc": cap["doc"], "table": table, "trail": res[1], "out": res[2]}

    def test_plant_1_the_pack_twins_cite_restored_for_one_row_is_red_and_names_the_cite(self):
        round_byref()
        cap = STATE["caps"]["round-byref"]
        self.assertEqual(mismatches(cap), {})                              # green first
        lines = cap["table"].split("\n")
        hit = [i for i, ln in enumerate(lines) if re.match(r"R\d+ IF action is \"CREATE-OP\" AND object is \"op:REVIEW\" AND payload\.definition\.cell is \"S\" THEN INSERT AFTER row WITH .*\"action\":\"declare-check\"", ln)]
        self.assertEqual(len(hit), 1)                                       # the one instance line of held old row 272
        self.assertIn('"rule_cited":"@rule_cited"', lines[hit[0]])
        lines[hit[0]] = lines[hit[0]].replace('"rule_cited":"@rule_cited"', '"rule_cited":"SOP"')
        bad = mismatches(self._translate("\n".join(lines)))
        self.assertEqual(sorted(bad), [272])
        self.assertIn('"cite": "SOP"', " ".join(bad[272]))

    def test_plant_2_the_pack_lines_unguarded_on_a_copy_is_red_on_all_four(self):
        round_byref()
        cap = STATE["caps"]["round-byref"]
        table = cap["table"]
        self.assertEqual(table.count(TG.RR1M_GUARD), 17)
        bad = mismatches(self._translate(table.replace(TG.RR1M_GUARD, "")))
        self.assertEqual(sorted(bad), OWED)


class T3OnlyTheseLinesMove(unittest.TestCase):
    def test_every_switch_off_writes_the_pinned_bytes(self):
        out, res = off_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), OFF["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), OFF["pack_ns"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-founding.lines")), OFF["held_cs"])
        self.assertEqual(sha(os.path.join(out, "held", "candidate-names.tsv")), OFF["held_ns"])
        self.assertEqual(res["red"], 0)
        out2, res2 = off_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), OFF["inline_cs"])
        self.assertEqual(res2["red"], 0)
        self.assertEqual([getattr(TG, k) for k in NF.ROUND_SWITCHES], [False] * len(NF.ROUND_SWITCHES))
        self.assertNotIn("R%d " % BAND_FIRST, STATE["caps"]["off-byref"]["table"])

    def test_the_rounds_pack_candidates_are_the_rounds(self):
        out, res = round_byref()
        self.assertEqual(sha(os.path.join(out, "candidate-founding.lines")), ROUND_PACK["byref_cs"])
        self.assertEqual(sha(os.path.join(out, "candidate-names.tsv")), ROUND_PACK["pack_ns"])
        out2, res2 = round_inline()
        self.assertEqual(sha(os.path.join(out2, "candidate-founding.lines")), ROUND_PACK["inline_cs"])
        self.assertEqual(sha(os.path.join(out2, "candidate-names.tsv")), ROUND_PACK["pack_ns"])

    def test_the_held_candidate_by_sha256_and_the_driver_is_green(self):
        out, res = round_byref()
        hd = os.path.join(out, "held")
        self.assertEqual(sha(os.path.join(hd, "candidate-founding.lines")), NEW_HELD["cs"])
        self.assertEqual(sha(os.path.join(hd, "candidate-names.tsv")), NEW_HELD["ns"])
        self.assertEqual(len(lines_of(hd)), NEW_HELD["lines"])
        self.assertEqual(len(names_of(hd)), NEW_HELD["names"])
        self.assertNotEqual(NEW_HELD["cs"], BASE_HELD["cs"])
        self.assertEqual(res["red"], 0, [n for n, ok, _l in res["checks"] if ok is False])
        cout, _cres = control_byref()
        self.assertEqual(sorted(names_of(hd).values()), sorted(names_of(os.path.join(cout, "held")).values()))          # the same 1116 names: nothing is born, only moved

    def test_only_the_check_rows_of_the_four_operation_rows_differ_from_the_control(self):
        out, _res = round_byref()
        cout, _cres = control_byref()
        d = diff_decoded(os.path.join(cout, "held"), os.path.join(out, "held"))
        self.assertEqual(len(d["base_only"]), DIFF_COUNTS["base_only"])
        self.assertEqual(len(d["new_only"]), DIFF_COUNTS["new_only"])
        self.assertEqual(sum(d["removed"].values()), DIFF_COUNTS["multiset_removed"])
        self.assertEqual(sum(d["added"].values()), DIFF_COUNTS["multiset_added"])
        self.assertEqual(d["common"], NEW_HELD["lines"] - DIFF_COUNTS["new_only"])          # NOTE[IV-A] was 7019 (7041 less 22); 7049 now (7071 less 22), the lines figure read from tests/baselines/DRIVER-OUTPUT-FIGURES.tsv
        # every line that differs is a line of an operation row's check (its object is one of the two operations, or a blob of a check instance)
        for ln in d["base_only"] + d["new_only"]:
            p = ln.split(" ")
            self.assertTrue(p[2] in ("<op:REVIEW>", "<op:FILE-RENAME>") or p[2].startswith("<blob:chk:op:FILE-RENAME:"), ln)
        # the multiset difference: the same lines but the rule-cited slot (the fifth piece), which was the pack twin's cite and is the operation row's own now
        def key(ln):
            p = ln.split(" ")
            return " ".join(p[:4] + ["*"] + p[5:])
        self.assertEqual(collections.Counter(key(x) for x in d["removed"].elements()), collections.Counter(key(x) for x in d["added"].elements()))
        self.assertEqual(sorted(set(x.split(" ")[4] for x in d["removed"].elements())), ["<FS-LAW-NAMESPACE>", "<SOP>"])
        self.assertEqual(sorted(set(x.split(" ")[4] for x in d["added"].elements())), ["<CAP-IS-LAW>"])
        # the cite of a check that names one is kept: the 'contains' instance row of old rows 131 and 307 still cites FS-LAW-NAMESPACE in the held candidate
        nd = decoded(os.path.join(out, "held"))
        cont = [x.split(" ") for x in nd if x.startswith("<PC_RUNTIME> <op:CREATE-RELATIONSHIP> <op:FILE-RENAME> <contains>")]
        self.assertGreaterEqual(len(cont), 4)
        self.assertEqual(sorted(set(p[4] for p in cont)), ["<FS-LAW-NAMESPACE>"])


class T4TheBand(unittest.TestCase):
    def test_the_band_is_34_lines_in_its_own_band_each_holding_on_one_held_row(self):
        round_byref()
        table = STATE["caps"]["round-byref"]["table"]
        ids = band_ids(table)
        self.assertEqual(ids, list(range(BAND_FIRST, BAND_LAST + 1)))
        self.assertEqual(len(ids), BAND_LINES)
        self.assertEqual(inside_a_part(ids), [])
        above = band_ids_3b(table)          # BUILD 3B's band stands above this one: one run of ids from TG.O1F_FIRST, clear of every part's range and of this band
        self.assertEqual(above, list(range(TG.O1F_FIRST, TG.O1F_FIRST + len(above))))
        self.assertGreater(TG.O1F_FIRST, BAND_LAST)
        self.assertEqual(inside_a_part(above), [])
        mine = band_ids_5b1(table)          # BUILD 5B-1's band stands above BUILD 3B's: one run of ids from TG.B5B1_FIRST, clear of every part's range and of the two bands below it
        self.assertEqual(mine, list(range(TG.B5B1_FIRST, TG.B5B1_FIRST + len(mine))))
        self.assertGreater(TG.B5B1_FIRST, TG.O1F_FIRST + len(above) - 1)
        self.assertEqual(inside_a_part(mine), [])
        rows = held_rows()
        for ln in table.split("\n"):
            m = re.match(r"R(\d+) ", ln)
            if m and BAND_FIRST <= int(m.group(1)) < TG.O1F_FIRST:
                parsed = TG.rule_table.parse_table(ln)[0]
                held = [i + 1 for i, r in enumerate(rows) if TG.rule_table.condition_holds(parsed, r)]
                self.assertEqual(len(held), 1, ln[:90])
                self.assertIn(held[0], OWED)

    def test_the_guard_stands_on_the_pack_lines_of_the_two_operations_and_on_no_other_line(self):
        round_byref()
        table = STATE["caps"]["round-byref"]["table"]
        guarded = [ln for ln in table.split("\n") if TG.RR1M_GUARD in ln]
        self.assertEqual(len(guarded), 17)          # old row 97's pair: instance + key (2); old rows 131's: 6 + 5 + 4 (15) -> the pack's lines: REVIEW 2, FILE-RENAME 15
        for ln in guarded:
            self.assertRegex(ln, r'^R\d+ IF action is CREATE-OP AND object is "(op:REVIEW|op:FILE-RENAME)" AND payload\.definition\.checks\[\]\.')
            self.assertLess(int(re.match(r"R(\d+) ", ln).group(1)), 3606)          # a line of the pack's chain, not of the band
        self.assertEqual(sorted(set(re.match(r'R\d+ IF action is CREATE-OP AND object is "([^"]+)"', ln).group(1) for ln in guarded)), ["op:FILE-RENAME", "op:REVIEW"])

    def test_plant_3_one_band_id_moved_inside_a_part_is_red(self):
        ids = list(range(BAND_FIRST, BAND_LAST + 1))
        self.assertEqual(inside_a_part(ids), [])
        planted = ids[:-1] + [1000]          # an id inside T5's range
        self.assertEqual(inside_a_part(planted), [(1000, "T5")])


class T5TwoRunsAndTheRealFiles(unittest.TestCase):
    def test_two_runs_are_byte_equal(self):
        out1, _ = round_byref()
        out2, _ = round_byref_again()
        for rel in ("candidate-founding.lines", "candidate-names.tsv", os.path.join("held", "candidate-founding.lines"), os.path.join("held", "candidate-names.tsv")):
            self.assertEqual(sha(os.path.join(out1, rel)), sha(os.path.join(out2, rel)), rel)

    def test_the_real_pack_and_the_held_world_are_unchanged(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)
        self.assertEqual(sha(STATE["pack"]), PACK_SHA)
        self.assertEqual(md5(STATE["held"]), HELD_MD5)


if __name__ == "__main__":
    unittest.main()
