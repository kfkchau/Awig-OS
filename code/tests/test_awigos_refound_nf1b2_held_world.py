# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a default-off flag on the new-founding driver that runs the held world's 388 rows, as one sequence, through the whole table
# chain on the six-key view and writes the held world's candidate by reference, every row either translated or listed with its reason, the unborn names listed with the rows that use them and never born). HOST ONLY: scratch copies,
# no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-NF1B2 - THE HELD WORLD'S CANDIDATE: tools/refound/new_founding.py --held-world-candidate
(plan sha256 98a0c261d4cd253985f64559df38de4317ddc1b0854f5f3fd52567e199dce473, archi's countersign at board :8751, dispatchable per :8808. The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.)

HOST ONLY. Every expected figure is typed by hand from the unit's A0 questions (A0-QUESTIONS.txt) and A2 runs, taken by command before this module was written (rule 16).

  T0    static: the flag is default OFF; the driver still imports only the standard library
  A2i   the flag off, and the pack's candidate with the flag on, equal NF1B1's outputs byte for byte (flag off d224e943..., by reference 4c779487..., names f8966d0e...)
  A2ii  EVERY ROW ACCOUNTED: translated 384 plus listed 4 = 388, none in both (read apart from the tool, from the two files); PLANT 1 one row removed from the accounting reds the count
  A2iii NO TEXT: every payload slot of the held world's candidate is one hash (read apart from the tool); no byte lost; every hash resolves
  A2iv  THE UNBORN STAY UNBORN: 4 names, 29 rows; PLANT 2 a copy that births one by hand is refused by the check; PLANT 3 a refusal for another reason reds the check
  A2v   two runs byte-equal; the real pack and the held world unchanged
  The lift ran on the six-key view (no envelope key in any row); the 359 held interim rows are listed.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import unittest

import driver_runs as DR          # NOTE[RR1O] the driver's output figures are read from tests/baselines/DRIVER-OUTPUT-FIGURES.tsv

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")

# ---- typed by hand from the unit's A0 questions and A2 runs (taken by command before this module was written) -----------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
NF1_CAND_SHA = DR.figure("off-inline", "pack-candidate", "sha256")          # NOTE[RR1O] was a hash literal
NF1_NAMES_SHA = DR.figure("off-inline", "pack-names", "sha256")          # NOTE[RR1O] was a hash literal
NF1B1_CAND_SHA = DR.figure("off-byref", "pack-candidate", "sha256")          # NOTE[RR1O] was a hash literal
HELD_CAND_SHA = DR.figure("off-held", "held-candidate", "sha256")          # NOTE[RR1O] was a hash literal
HELD_NAMES_SHA = DR.figure("off-held", "held-names", "sha256")          # NOTE[RR1O] was a hash literal
HELD_ROWS, TRANSLATED, LISTED = 388, 384, 4
LISTED_OLD_ROWS = [163, 166, 167, 388]
REFUSED, N_UNBORN, N_HELD_INTERIM = 29, 4, DR.figure_int("off-held", "held-interim", "rows")          # NOTE[RR1O] the interim rows are read from the file (was typed 361)
UNBORN_ROWS = {"class:category_pack": 23, "attestation": 4, "dual-audit-record": 1, "dual-audit-b-record": 1}
LINES, KEPT_ROWS, SLOTS, N_BLOB_FILES, N_NAMES = DR.figure_int("off-held", "held-candidate", "lines"), DR.figure_int("off-held", "held-candidate", "kept_rows"), DR.figure_int("off-held", "held-candidate", "slots"), DR.figure_int("off-held", "held-candidate", "blob_files"), DR.figure_int("off-held", "held-names", "lines")          # NOTE[RR1O] read from the file (were typed 5145, 5174, 860, 490, 1099)
# NOTE[IV-B] PART IV-B's counted change: the held world candidate (the pack chain's rows with the held world's) gains TWO NAME rows, each the one-key structure below (the file's slot count, 863, holds both: n == SLOTS is checked apart from the tool), and the pack's
# combined table gains FOUR lines (the word-birth line and the three place rows of CREATE-SPACE, CREATE-ROLE and GRANT). No file holds the per-kind figures or the table's count, so the change is named here and the figures it moves are computed from it.
IV_B_NAME_ROWS, IV_B_PACK_LINES = 2, 4
IV_B_TEXT = '{"type":"reference"}'
IV_B_BYTES = len(IV_B_TEXT.encode("utf-8"))
CLASSES = {"BLOB-CONTENT": 328, "STRUCTURE": 533 + IV_B_NAME_ROWS}          # AWIG-LF2: BLOB-CONTENT was 577 (the blob report lists each blob once: 577 less 249)
DEAD, ROWS_OUT = DR.figure_int("off-held", "held-candidate", "dead_lines"), DR.figure_int("off-held", "held-candidate", "rows_out")          # NOTE[RR1O] read from the file (were typed 548, 5975)
# kind: (rows with a payload, blob content rows, structure rows, free text rows, values kept, bytes moved out, bytes of the blobs written, slot bytes before)
KINDS = {"PACK": (134, 0, 134, 0, 0, 17170, 17170, 17304), "NAME": (211 + IV_B_NAME_ROWS, 0, 211 + IV_B_NAME_ROWS, 0, 0, 4281 + IV_B_NAME_ROWS * IV_B_BYTES, 4281 + IV_B_NAME_ROWS * IV_B_BYTES, 4492 + IV_B_NAME_ROWS * (IV_B_BYTES + 1)), "BLOB": (328, 328, 0, 0, 0, 129218, 129218, 134439),
         "INSERT": (66, 0, 66, 0, 0, 2101, 2101, 2167), "DECLARE-CHECK": (122, 0, 122, 0, 0, 4490, 4490, 4612)}
BYTES_BEFORE, BYTES_AFTER = DR.figure_int("off-held", "held-candidate", "bytes_before_slots"), DR.figure_int("off-held", "held-candidate", "bytes_after_slots")          # NOTE[RR1O] read from the file (were typed 546758, 445685)

SCRATCH = []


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


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-nf1b2-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


NF = load("awigos_nf1b2_driver_under_test", TOOL)


def make_args(out, flags):
    d = scratch()
    pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    return NF.parse_args(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--skip-own-checks"] + list(flags))


PACK_LINES_BEFORE_IV_A, PACK_LINES_CHANGE_IV_A = 3523, 1          # NOTE[IV-A] the held world table's pack lines before PART IV-A, and the part's change of them (+1 as the run now counts: the part's 15 added and 2 removed rows are mostly outside this table)


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_and_the_imports_are_the_standard_library(self):
        base = ["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t"]
        self.assertIs(NF.parse_args(base).held_world_candidate, False)
        self.assertIs(NF.parse_args(base + ["--held-world-candidate"]).held_world_candidate, True)
        for ln in read(TOOL).split("\n"):
            m = re.match(r"^(?:import|from) (\w+)", ln)
            if m:
                self.assertIn(m.group(1), ("argparse", "collections", "contextlib", "copy", "hashlib", "importlib", "io", "json", "os", "re", "shutil", "sys"), ln)

    def test_the_one_key_guard_does_not_count_an_attestation_row_that_has_a_hash_detail_and_no_payload(self):
        # the repair of guard_count (board :8823): a row with a sha256 detail and NO payload (an attestation) has no slot and is not a breach of the one-key guard.
        # The old helper counted it (1); the repaired helper counts only rows that hold a payload (0). This test fails on the old helper.
        det = NF.lf.Detailed("obj", NF.L.HASH_PREFIX + "0" * 64)
        attest = {"object": det, "payload": None}
        self.assertEqual(NF.guard_count([attest]), 0)
        self.assertEqual(NF.guard_count([{"object": det}]), 0)                                 # no payload key at all
        two_key = {"object": det, "payload": {NF.L.K_CONTENT: "x", "note": "y"}}
        self.assertEqual(NF.guard_count([attest, two_key]), 1)                                # the control: a payload row with a second key still counts


class Run(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = scratch()
        cls.a0 = make_args(os.path.join(root, "off"), [])
        cls.r0 = NF.run(cls.a0)
        cls.aA = make_args(os.path.join(root, "heldA"), ["--held-world-candidate"])
        cls.rA = NF.run(cls.aA)
        cls.aB = make_args(os.path.join(root, "heldB"), ["--held-world-candidate", "--by-reference"])
        cls.rB = NF.run(cls.aB)
        cls.aC = make_args(os.path.join(root, "heldC"), ["--held-world-candidate"])
        cls.rC = NF.run(cls.aC)
        cls.hd = os.path.join(cls.aA.out, "held")
        cls.h = cls.rA["held"]

    # ---- A2 (v) and A2 (i) -----------------------------------------------------------------------------------------------------------------------------------------------------------------
    def test_real_pack_and_held_world_untouched(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)
        for a in (self.a0, self.aA, self.aB, self.aC):
            self.assertEqual(sha(a.pack), PACK_SHA)
            self.assertEqual(md5(a.held_world), HELD_MD5)

    def test_flag_off_and_the_pack_candidate_with_the_flag_on_are_nf1b1s_outputs(self):
        for a, cand in ((self.a0, NF1_CAND_SHA), (self.aA, NF1_CAND_SHA), (self.aC, NF1_CAND_SHA), (self.aB, NF1B1_CAND_SHA)):
            self.assertEqual(sha(os.path.join(a.out, "candidate-founding.lines")), cand)
            self.assertEqual(sha(os.path.join(a.out, "candidate-names.tsv")), NF1_NAMES_SHA)
        self.assertFalse(os.path.exists(os.path.join(self.a0.out, "held")))
        self.assertIsNone(self.r0["held"])
        self.assertEqual(len(os.listdir(os.path.join(self.a0.out, "blobs"))), DR.figure_int("off-inline", "pack-candidate", "blob_files"))
        self.assertEqual(len(os.listdir(os.path.join(self.aA.out, "blobs"))), DR.figure_int("off-inline", "pack-candidate", "blob_files"))          # the pack's blob folder is not touched either

    def test_every_check_green(self):
        for r in (self.rA, self.rB, self.rC):
            bad = [(n, ls) for n, ok, ls in r["checks"] if not ok]
            self.assertEqual(r["red"], 0, bad)
            self.assertEqual(len([n for n, _o, _l in r["checks"] if n.startswith("(H")]), 5)
        self.assertEqual(len([n for n, _o, _l in self.r0["checks"] if n.startswith("(H")]), 0)

    def test_two_runs_and_the_two_flag_sets_write_the_same_held_world(self):
        files = sorted(f for f in os.listdir(self.hd))
        self.assertIn("candidate-founding.lines", files)
        for other in (self.aB, self.aC):
            od = os.path.join(other.out, "held")
            self.assertEqual(sorted(os.listdir(od)), files)
            for f in files:
                if f == "blobs":
                    self.assertEqual(sorted(os.listdir(os.path.join(od, f))), sorted(os.listdir(os.path.join(self.hd, f))))
                else:
                    self.assertEqual(read(os.path.join(od, f)), read(os.path.join(self.hd, f)), f)

    # ---- the held world's candidate ----------------------------------------------------------------------------------------------------------------------------------------------------
    def test_the_figures(self):
        self.assertEqual(sha(os.path.join(self.hd, "candidate-founding.lines")), HELD_CAND_SHA)
        self.assertEqual(sha(os.path.join(self.hd, "candidate-names.tsv")), HELD_NAMES_SHA)
        self.assertEqual(len(read(os.path.join(self.hd, "candidate-founding.lines")).splitlines()), LINES)
        self.assertEqual(len(read(os.path.join(self.hd, "candidate-names.tsv")).splitlines()), N_NAMES)
        self.assertEqual(len(self.h["cand"]["rows"]), KEPT_ROWS)
        self.assertEqual(self.h["rows_out"], ROWS_OUT)
        self.assertEqual(self.h["dead"], DEAD)
        self.assertEqual(len(os.listdir(os.path.join(self.hd, "blobs"))), N_BLOB_FILES)
        self.assertEqual(len(read(os.path.join(self.hd, "HELD-INTERIM.tsv")).splitlines()) - 1, N_HELD_INTERIM)
        # NOTE[IV-A] the pack count was typed 3523 (NF1's combined table of the held world's pack chain, built inside the run and written to no file). PART IV-A moved it by one counted row; no file holds this table's count, so the base stays typed and the change is the one new bare number, PACK_LINES_CHANGE_IV_A
        pack_n = PACK_LINES_BEFORE_IV_A + PACK_LINES_CHANGE_IV_A + IV_B_PACK_LINES          # NOTE[IV-B] was 3524
        self.assertEqual(self.h["counts"], {"pack": pack_n, "H1": 18, "KY1": 280})            # NF1's combined table, H1's world lines, KY1's lines
        got = {}
        for e in self.h["br"]["entries"]:
            got[e["cls"]] = got.get(e["cls"], 0) + 1
        self.assertEqual(got, CLASSES)

    def test_every_row_accounted_read_from_the_files(self):
        t = [r.split("\t") for r in read(os.path.join(self.hd, "HELD-WORLD-TRANSLATED.tsv")).splitlines()[1:]]
        l = [r.split("\t") for r in read(os.path.join(self.hd, "HELD-WORLD-LISTED.tsv")).splitlines()[1:]]
        self.assertEqual((len(t), len(l)), (TRANSLATED, LISTED))
        tw, lw = set(int(r[0]) for r in t), set(int(r[0]) for r in l)
        self.assertFalse(tw & lw)
        self.assertEqual(tw | lw, set(range(1, HELD_ROWS + 1)))
        self.assertEqual(sorted(lw), LISTED_OLD_ROWS)
        self.assertEqual(set(r[2] for r in l), {"unborn-name"})
        self.assertEqual(len(read(HELD_WORLD).splitlines()), HELD_ROWS)                     # the count is the file's, read apart from the tool

    def test_kl1_the_held_world_is_translated_without_the_frame_of_kinds_and_without_the_kept_prefixes(self):
        names = [ln.split("\t")[1] for ln in read(os.path.join(self.hd, "candidate-names.tsv")).splitlines()]
        for n in ("class:class", "class:kind", "class:record", "class:tunnel", "class:category_pack", "class:info_space", "class:operation", "class:standing_item", "class:view"):          # KL1 part 2: the two classes of the operations and the views bear in the pack candidate only
            self.assertNotIn(n, names)          # as at base: the held world bears none of the frame and every class word is stripped
        self.assertEqual(self.h["cand"]["kept"], set())

    def test_the_unborn_are_listed_with_their_rows_and_stay_unborn(self):
        u = [r.split("\t") for r in read(os.path.join(self.hd, "HELD-UNBORN.tsv")).splitlines()[1:]]
        by = {}
        for r in u:
            by[r[0]] = by.get(r[0], 0) + 1
        self.assertEqual(by, UNBORN_ROWS)
        self.assertEqual(len(u), REFUSED)
        self.assertEqual(sorted(self.h["cand"]["unborn"]), sorted(UNBORN_ROWS))
        self.assertEqual(len(self.h["cand"]["unborn"]), N_UNBORN)
        objs = set(r.get("object") for r in self.h["cand"]["rows"])
        for n in UNBORN_ROWS:
            self.assertNotIn(n, objs)                                                        # nothing births it
        self.assertEqual(self.h["acc"]["refused"].__len__(), REFUSED)

    def test_every_slot_is_one_hash_read_apart_from_the_tool(self):
        lines = read(os.path.join(self.hd, "candidate-founding.lines")).splitlines()
        n = 0
        for ln in lines:
            head, tab, slot = ln.partition("\t")
            self.assertEqual(len(head.split(" ")), 8)
            if tab:
                n += 1
                self.assertTrue(re.fullmatch(r"sha256:[0-9a-f]{64}", slot), slot)
                self.assertTrue(os.path.isfile(os.path.join(self.hd, "blobs", slot[7:])))
        self.assertEqual(n, SLOTS)
        rows = [r.split("\t") for r in read(os.path.join(self.hd, "PAYLOAD-MOVED-BY-KIND.tsv")).splitlines()[1:]]
        self.assertEqual(dict((r[0], tuple(int(x) for x in r[1:])) for r in rows), KINDS)
        self.assertEqual(sum(len(x.encode("utf-8")) for x in self.h["plain"]), BYTES_BEFORE)
        self.assertEqual(sum(len(x.encode("utf-8")) for x in self.h["flagged"]), BYTES_AFTER)
        self.assertEqual(len(read(os.path.join(self.hd, "STRUCTURES.tsv")).splitlines()) - 1, CLASSES["STRUCTURE"])

    def test_the_six_key_view_no_envelope_key(self):
        env = {"record_id", "seq", "record_time", "submission_time", "occurrence_time", "origin", "evidence_summary", "provenance", "content_form", "refs", "refused"}
        for r in self.h["cand"]["rows"]:
            self.assertFalse(set(r) & env)

    # ---- the plants of the plan, each the live data with ONE term changed -----------------------------------------------------------------------------------------------------------------
    def test_plant_1_one_row_removed_reds_the_count(self):
        acc = self.h["acc"]
        ok, _l = NF.check_held_accounted(acc, HELD_ROWS)
        self.assertTrue(ok)                                                                   # the control
        gone = dict(acc, translated=acc["translated"][1:])                                    # one held row removed
        ok, lines = NF.check_held_accounted(gone, HELD_ROWS)
        self.assertFalse(ok)
        self.assertIn("383 plus listed 4 is 387", " ".join(lines))
        twice = dict(acc, listed=acc["listed"] + [dict(acc["translated"][0], reason="x", text="x")])      # a row in both
        ok, lines = NF.check_held_accounted(twice, HELD_ROWS)
        self.assertFalse(ok)
        self.assertIn("in both", " ".join(lines))

    def test_plant_2_a_copy_that_births_an_unborn_name_is_refused(self):
        rows, unborn, refused = self.h["cand"]["rows"], self.h["cand"]["unborn"], self.h["acc"]["refused"]
        ok, _l = NF.check_held_unborn(rows, unborn, refused)
        self.assertTrue(ok)                                                                   # the control
        for name in unborn:
            bad = list(rows) + [{"actor": "PC_RUNTIME", "action": "found-name", "object": name}]
            ok, lines = NF.check_held_unborn(bad, unborn, refused)
            self.assertFalse(ok, name)
            self.assertIn("births an unborn name", " ".join(lines))

    def test_plant_3_a_refusal_for_another_reason_reds_the_unborn_check(self):
        rows, unborn, refused = self.h["cand"]["rows"], self.h["cand"]["unborn"], self.h["acc"]["refused"]
        other = list(refused) + [dict(refused[0], text="unknown-field fields this form has no piece for: seq")]
        ok, lines = NF.check_held_unborn(rows, unborn, other)
        self.assertFalse(ok)
        self.assertIn("other than an unborn name", " ".join(lines))
        stray = list(refused) + [dict(refused[0], text="names with no usable birth: action some-other-thing")]
        ok, lines = NF.check_held_unborn(rows, unborn, stray)
        self.assertFalse(ok)
        self.assertIn("not in the unborn list", " ".join(lines))

    def test_plant_4_an_envelope_key_left_on_a_row_reds_the_six_key_check(self):
        rows = self.h["cand"]["rows"]
        env = ["seq", "record_id"]
        ok, _l = NF.check_held_six_key(rows, env)
        self.assertTrue(ok)                                                                   # the control
        bad = list(rows)
        bad[0] = dict(rows[0], seq=1)
        ok, lines = NF.check_held_six_key(bad, env)
        self.assertFalse(ok)


if __name__ == "__main__":
    unittest.main()
