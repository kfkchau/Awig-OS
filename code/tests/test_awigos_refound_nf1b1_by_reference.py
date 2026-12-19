# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a default-off flag on the new-founding driver that writes every payload slot of the candidate row file as one
# value of the written alphabet or as the hash of a blob, moves every free text and every structure whole into the blob folder by its sha256, lists every structure for the lift, and proves by count that no payload byte
# is lost). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-NF1B1 - THE BY-REFERENCE FLAG: tools/refound/new_founding.py --by-reference
(plan sha256 ee433f07ac44f121e025a36c091dd8872d8e7e7fca73ae39886ec4852a0bbca6, archi's countersign at board :8751. The binding read for tests/suite_classes.py is the tool's path: tools/refound/new_founding.py.)

HOST ONLY. Every expected figure is typed by hand from the unit's A0 questions (A0-QUESTIONS.txt) and A2 runs, taken by command before this module was written (rule 16).

  T0  static: the flag is default OFF; the driver still imports only the standard library
  A2i   the flag off: candidate-founding.lines and candidate-names.tsv equal NF1's byte for byte (and the 413 blob files)
  A2ii  the flag on: every payload slot is one id or one sha256 hash (checked here apart from the tool), every head is the flag-off head, no ninth piece
  A2iii no byte lost: per kind of row the bytes moved out equal the bytes of the blobs written for them; each payload rebuilds from its slot and blob; the row file lost exactly the bytes the table says
  A2iv  every hash resolves
  A2v   STRUCTURES.tsv holds the A0 count (66)
  A2vi  two runs byte-equal; the real pack and the held world untouched
  CLASSIFIER (board :8780): every JSON-object payload that is not a blob row's content is a STRUCTURE whatever its leaf count; DECLARE-CHECK's 72 are listed
  PLANTS, each the live data with ONE term changed, control green first: 1 a text payload left in one slot reds A2ii; 2 one blob not written reds A2iii; 3 one blob changed by a byte reds A2iv (and A2iii);
        4 one row dropped from STRUCTURES.tsv reds A2v; 5 a payload that is not a JSON object is refused by name; 6 a JSON-object payload classed as text reds A2v; 7 a blob row with a second key is a structure and is listed (the one-key guard, board :8792: the count of such rows is 0, the plant makes it 1)
"""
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
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(EVIDENCE, "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")

# ---- typed by hand from the unit's A0 questions and A2 runs (taken by command before this module was written) -----------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
NF1_CAND_SHA = DR.figure("off-inline", "pack-candidate", "sha256")          # NOTE[RR1O] was a hash literal
NF1_NAMES_SHA = DR.figure("off-inline", "pack-names", "sha256")          # NOTE[RR1O] was a hash literal
FLAG_CAND_SHA = DR.figure("off-byref-pack", "pack-candidate", "sha256")          # NOTE[RR1O] was a hash literal
ROWS, N_BLOB_FILES_OFF, N_BLOB_FILES_ON = DR.figure_int("off-inline", "pack-candidate", "lines"), DR.figure_int("off-inline", "pack-candidate", "blob_files"), DR.figure_int("off-byref-pack", "pack-candidate", "blob_files")          # NOTE[RR1O] were typed 3288, 413, 604
# the classifier of board :8780: a blob row is BLOB-CONTENT, every other payload is a JSON object and a STRUCTURE; no payload is free text (a bare string) or a bare value
# NOTE[IV-B] PART IV-B's counted change: the chain's copy gains ONE word-birth line (the attribute word 'lies_in'), a NAME row whose payload is the one-key structure below; the three place rows (CREATE-SPACE, CREATE-ROLE, GRANT) carry no payload. No file holds
# the per-kind figures (the baseline holds lines, bytes and blob files only), so the change is named once here and every figure it moves is computed from it: one more structure (one leaf), its bytes, and the one newline its slot held before the flag.
IV_B_ROWS = 1
IV_B_TEXT = '{"type":"reference"}'
IV_B_BYTES = len(IV_B_TEXT.encode("utf-8"))
# NOTE[B3B] the plain run of this module (no round flag: its COMBINED-TABLE holds no line of the band of part O1) now bears EIGHT more NAME rows of the same one-key form {"type":"reference"} than the IV-B census above (read by command over the run: 137 NAME rows, 345 structures, 298 of them with one leaf). They are the founded attribute names that the builds after IV-B birth (not BUILD 3B's: its band is off here); named once, each figure below is computed from the count.
LATER_NAME_ROWS = 8
CLASSES = {"BLOB-CONTENT": 420, "STRUCTURE": 336 + IV_B_ROWS + LATER_NAME_ROWS}
STRUCTURES_BY_KIND = {"PACK": 85, "NAME": 128 + IV_B_ROWS + LATER_NAME_ROWS, "INSERT": 51, "DECLARE-CHECK": 72}
# kind: (rows with a payload, blob content rows, structure rows, free text rows, values kept, bytes moved out, bytes of the blobs written, slot bytes before)
KINDS = {"PACK": (85, 0, 85, 0, 0, 16869, 16869, 16954), "NAME": (128 + IV_B_ROWS + LATER_NAME_ROWS, 0, 128 + IV_B_ROWS + LATER_NAME_ROWS, 0, 0, 2593 + IV_B_BYTES + LATER_NAME_ROWS * IV_B_BYTES, 2593 + IV_B_BYTES + LATER_NAME_ROWS * IV_B_BYTES, 2721 + IV_B_BYTES + IV_B_ROWS + LATER_NAME_ROWS * (IV_B_BYTES + 1)), "BLOB": (420, 420, 0, 0, 0, 181345, 181345, 188072),
         "INSERT": (51, 0, 51, 0, 0, 1709, 1709, 1760), "DECLARE-CHECK": (72, 0, 72, 0, 0, 2655, 2655, 2727)}
BYTES_BEFORE, BYTES_AFTER = DR.figure_int("off-inline", "pack-candidate", "bytes"), DR.figure_int("off-byref-pack", "pack-candidate", "bytes")          # NOTE[RR1O] were typed 466429, 308576
LEAVES = (289 + IV_B_ROWS + LATER_NAME_ROWS, 26, 7, 14)                    # structures holding exactly 1, 2, 3 and more than 3 leaf values
SLOT_BYTES_BEFORE = 212234 + (IV_B_BYTES + IV_B_ROWS) * (1 + LATER_NAME_ROWS)          # NOTE[IV-B] the one added NAME row: its payload bytes and its one newline
LINE_353_HASH = "e1db0b7c37825a4703a92c0878ac15e41efec73ad55895cc237d1b73fafdae2e"
LINE_353_NOW = 405          # NOTE[B4A3] 405 now (read by command from the flagged candidate: ONE place link of a rule stands before it, AWIG-SW6E BUILD 4A-3 (a)); was 404, RE-CUT ON PURPOSE.   NOTE[B3B] 404 then (read by command: the line of the flagged candidate that ends at the hash below); was 397 ; the earlier notes follow:         # NOTE[MEND] the row that stood at main-candidate line 353 stands at 369, then at 374: 16 of the 18 rows of KL1 version 3 part 1 are inserted before it, then 5 of the 99 new lines of KL1 version 3 part 4B (the kind link of class:rule and the first rules' links), then 10 of the 423 new rows of KL1 version 3 part 2B (384) ; NOTE[MEND] then 10 of the 77 new rows before the cut of FR1 part 1C version 5 R1 (the frame's births and the value links) are inserted before it (394)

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
    d = tempfile.mkdtemp(prefix="awigos-nf1b1-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


NF = load("awigos_nf1b1_driver_under_test", TOOL)


def make_args(out, by_ref):
    d = scratch()
    pack, held, stream = os.path.join(d, "pack-copy.json"), os.path.join(d, "held-copy.jsonl"), os.path.join(d, "stream-copy.txt")
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    argv = ["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out, "--skip-own-checks"]
    if by_ref:
        argv.append("--by-reference")
    return NF.parse_args(argv)


class T0Static(unittest.TestCase):
    def test_the_flag_is_default_off_and_the_imports_are_the_standard_library(self):
        self.assertIs(NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t"]).by_reference, False)
        self.assertIs(NF.parse_args(["--pack", "p", "--held-world", "h", "--obs-stream", "s", "--out", "o", "--table2", "t", "--by-reference"]).by_reference, True)
        src = read(TOOL)
        for ln in src.split("\n"):
            m = re.match(r"^(?:import|from) (\w+)", ln)
            if m:
                self.assertIn(m.group(1), ("argparse", "collections", "contextlib", "copy", "hashlib", "importlib", "io", "json", "os", "re", "shutil", "sys"), ln)


class Run(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = scratch()
        cls.a0 = make_args(os.path.join(root, "off"), False)
        cls.r0 = NF.run(cls.a0)
        cls.a1 = make_args(os.path.join(root, "on1"), True)
        cls.r1 = NF.run(cls.a1)
        cls.a2 = make_args(os.path.join(root, "on2"), True)
        cls.r2 = NF.run(cls.a2)
        cls.on = cls.a1.out
        cls.flagged = read(os.path.join(cls.on, "candidate-founding.lines")).splitlines(True)
        cls.plain = read(os.path.join(cls.a0.out, "candidate-founding.lines")).splitlines(True)

    # ---- A2 (vi) -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    def test_real_pack_and_held_world_untouched(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(md5(HELD_WORLD), HELD_MD5)
        for a in (self.a0, self.a1, self.a2):
            self.assertEqual(sha(a.pack), PACK_SHA)
            self.assertEqual(md5(a.held_world), HELD_MD5)

    # ---- A2 (i) the flag off is NF1's candidate ---------------------------------------------------------------------------------------------------------------------------------------------------
    def test_flag_off_is_nf1s_candidate_byte_for_byte(self):
        self.assertEqual(sha(os.path.join(self.a0.out, "candidate-founding.lines")), NF1_CAND_SHA)
        self.assertEqual(sha(os.path.join(self.a0.out, "candidate-names.tsv")), NF1_NAMES_SHA)
        self.assertEqual(len(os.listdir(os.path.join(self.a0.out, "blobs"))), N_BLOB_FILES_OFF)
        self.assertEqual(self.r0["red"], 0)
        for f in ("PAYLOAD-MOVED.tsv", "STRUCTURES.tsv", "PAYLOAD-MOVED-BY-KIND.tsv"):
            self.assertFalse(os.path.exists(os.path.join(self.a0.out, f)), f)
        self.assertIsNone(self.r0["by_ref"])

    def test_every_check_green_with_the_flag_on(self):
        bad = [(n, ls) for n, ok, ls in self.r1["checks"] if not ok]
        self.assertEqual(self.r1["red"], 0, bad)
        names = [n for n, _ok, _ls in self.r1["checks"] if "BY REFERENCE" in n]
        self.assertEqual(len(names), 4)

    def test_the_names_file_and_the_other_files_are_as_without_the_flag(self):
        self.assertEqual(sha(os.path.join(self.on, "candidate-names.tsv")), NF1_NAMES_SHA)
        for f in ("positions.tsv", "NAME-GROUPS.tsv", "HELD-INTERIM.tsv", "MOVES.jsonl", "CLEARS.jsonl", "COMBINED-TABLE.txt"):
            self.assertEqual(read(os.path.join(self.on, f)).replace(self.on, "<O>"), read(os.path.join(self.a0.out, f)).replace(self.a0.out, "<O>"), f)
        self.assertEqual(sha(os.path.join(self.on, "candidate-founding.lines")), FLAG_CAND_SHA)

    # ---- A2 (ii) one value or one hash, checked here apart from the tool -----------------------------------------------------------------------------------------------------------------------------
    def test_every_slot_is_one_id_or_one_hash_and_every_head_is_unchanged(self):
        self.assertEqual(len(self.flagged), ROWS)
        self.assertEqual(len(self.plain), ROWS)
        n = 0
        for f, p in zip(self.flagged, self.plain):
            fh, ft, slot = f.rstrip("\n").partition("\t")
            ph, pt, _ = p.rstrip("\n").partition("\t")
            self.assertEqual(fh, ph)
            self.assertEqual(len(fh.split(" ")), 8)                      # eight pieces, no ninth
            self.assertEqual(bool(ft), bool(pt))
            if ft:
                n += 1
                self.assertTrue(re.fullmatch(r"z\.[0-9A-Za-z]+|sha256:[0-9a-f]{64}", slot), slot)
        self.assertEqual(n, sum(CLASSES.values()))

    def test_line_353_ends_at_its_hash_and_the_blob_holds_the_text(self):
        slot = self.flagged[LINE_353_NOW - 1].rstrip("\n").partition("\t")[2]
        self.assertEqual(slot, "sha256:" + LINE_353_HASH)
        self.assertEqual(read(os.path.join(self.on, "blobs", LINE_353_HASH)), "consistency check")

    def test_the_classes_every_json_object_payload_is_a_structure(self):
        es = self.r1["by_ref"]["entries"]
        got = {}
        for e in es:
            got[e["cls"]] = got.get(e["cls"], 0) + 1
        self.assertEqual(got, CLASSES)
        by_kind = {}
        for e in es:
            if e["cls"] == "STRUCTURE":
                by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1
        self.assertEqual(by_kind, STRUCTURES_BY_KIND)
        def one(kind, text):                        # NOTE[IV-A] a row is found by what it says (its kind and its payload text), not by a line number: PART IV-A added rows before them and a typed number moves with every such part
            found = [e for e in es if e["kind"] == kind and e["text"] == text]
            self.assertEqual(len(found), 1, (kind, text, [e["line"] for e in found]))
            return found[0]
        # mgr's row (board :8772): the first DECLARE-CHECK row, line 962, {"instance":"chk:op:BIND-DEVICE:0"}, one key one value, is a single-leaf STRUCTURE and is listed
        # NOTE[MEND] that row stood at line 962, then 978, and stood at 982, and stands at 1047 now: 16 of the 18 rows of KL1 version 3 part 1 and 4 of the 147 rows of KL1 version 3 part 2 are inserted before it (982), then 65 of the 99 new lines of KL1 version 3 part 4B (1047), then 109 of the 423 new rows of KL1 version 3 part 2B (1156), then 11 of the 77 new rows before the cut of FR1 part 1C version 5 R1 (1167)
        first = one("DECLARE-CHECK", '{"instance":"chk:op:BIND-DEVICE:0"}')          # NOTE[IV-A] was by_line[1170] (the line is 1170 still: no row of the part stands before it)
        self.assertEqual((first["kind"], first["cls"], first["keys"], first["text"]), ("DECLARE-CHECK", "STRUCTURE", "instance", '{"instance":"chk:op:BIND-DEVICE:0"}'))
        listed = [r.split("\t") for r in read(os.path.join(self.on, "STRUCTURES.tsv")).splitlines()[1:]]
        self.assertIn(str(first["line"]), [r[0] for r in listed])
        self.assertEqual(sum(1 for r in listed if r[1] == "DECLARE-CHECK"), 72)
        # the four earlier name-valued payloads and the one kept id are structures too now
        # NOTE[IV-A] were lines 2031, 2036, 2041, 3220, 3221; PART IV-A's counted change (15 rows added, 2 removed, 2 changed) moved them to 2041, 2046, 2051, 3235, 3236; now found by their kind and payload text (the three name-valued PACK rows, the two INSERT instance rows of founding-openness)
        for kind, text in (("PACK", '{"name":"system:clock"}'), ("PACK", '{"name":"system:succession"}'), ("PACK", '{"name":"system:root-authority"}'),
                           ("INSERT", '{"instance":"cnd:grant:founding-openness:0"}'), ("INSERT", '{"instance":"out:grant:founding-openness"}')):
            self.assertEqual(one(kind, text)["cls"], "STRUCTURE", text)

    # ---- A2 (iii) no byte lost ---------------------------------------------------------------------------------------------------------------------------------------------------------------
    def test_per_kind_bytes_out_equal_bytes_of_the_blobs_written(self):
        rows = [ln.split("\t") for ln in read(os.path.join(self.on, "PAYLOAD-MOVED-BY-KIND.tsv")).splitlines()[1:]]
        self.assertEqual(dict((r[0], tuple(int(x) for x in r[1:])) for r in rows), KINDS)
        for k, v in KINDS.items():
            self.assertEqual(v[5], v[6])
        self.assertEqual(sum(v[7] for v in KINDS.values()), SLOT_BYTES_BEFORE)

    def test_the_row_file_lost_exactly_the_bytes_the_table_says(self):
        self.assertEqual(sum(len(x.encode("utf-8")) for x in self.plain), BYTES_BEFORE)
        self.assertEqual(sum(len(x.encode("utf-8")) for x in self.flagged), BYTES_AFTER)

    def test_each_payload_rebuilds_from_its_slot_and_blob(self):
        old = self.plain
        for e in self.r1["by_ref"]["entries"]:
            slot = self.flagged[e["line"] - 1].rstrip("\n").partition("\t")[2]
            data = read(os.path.join(self.on, "blobs", slot[len("sha256:"):]))
            want = old[e["line"] - 1].rstrip("\n").partition("\t")[2]
            self.assertEqual(json.dumps({"content": data}, separators=(",", ":"), ensure_ascii=False) if e["cls"] == "BLOB-CONTENT" else data, want, e["line"])

    # ---- A2 (iv) (v) ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    def test_every_hash_resolves(self):
        bd = os.path.join(self.on, "blobs")
        files = os.listdir(bd)
        self.assertEqual(len(files), N_BLOB_FILES_ON)
        for f in files:
            self.assertEqual(sha(os.path.join(bd, f)), f)
        for ln in self.flagged:
            slot = ln.rstrip("\n").partition("\t")[2]
            if slot.startswith("sha256:"):
                self.assertIn(slot[7:], files)

    def test_the_structures_are_the_a0_count(self):
        t = read(os.path.join(self.on, "STRUCTURES.tsv")).splitlines()
        self.assertEqual(len(t) - 1, CLASSES["STRUCTURE"])
        self.assertEqual(t[0].split("\t"), ["line", "kind", "top_keys", "leaf_values", "bytes", "hash"])
        leaves = [int(r.split("\t")[3]) for r in t[1:]]
        # A0-QUESTIONS-delta: the leaf values inside the 336 structures: 289 hold exactly one (listed all the same: the key path is information), 26 hold 2, 7 hold 3, 14 hold more
        self.assertEqual((leaves.count(1), leaves.count(2), leaves.count(3), sum(1 for n in leaves if n > 3)), LEAVES)
        self.assertEqual(len(read(os.path.join(self.on, "PAYLOAD-MOVED.tsv")).splitlines()) - 1, sum(CLASSES.values()))
        self.assertFalse(os.path.exists(os.path.join(self.on, "VALUES-KEPT.tsv")))        # no payload is a bare value: nothing is kept in a slot

    def test_two_runs_byte_equal(self):
        for f in ("candidate-founding.lines", "candidate-names.tsv", "PAYLOAD-MOVED.tsv", "PAYLOAD-MOVED-BY-KIND.tsv", "STRUCTURES.tsv", "SIZE-REPORT.txt", "CANDIDATE-SHA256.txt", "INDEX.txt"):
            self.assertEqual(read(os.path.join(self.a1.out, f)).replace(self.a1.out, "<O>"), read(os.path.join(self.a2.out, f)).replace(self.a2.out, "<O>"), f)
        self.assertEqual(sorted(os.listdir(os.path.join(self.a1.out, "blobs"))), sorted(os.listdir(os.path.join(self.a2.out, "blobs"))))

    # ---- the plants of the plan, each the live data with ONE term changed ---------------------------------------------------------------------------------------------------------------------------
    def test_plant_1_a_text_payload_left_in_one_slot(self):
        ok, _l = NF.check_br_slots(self.flagged, self.plain)
        self.assertTrue(ok)                                          # the control
        i = next(k for k, ln in enumerate(self.plain) if '"text":' in ln)
        bad = list(self.flagged)
        bad[i] = self.plain[i]
        ok, lines = NF.check_br_slots(bad, self.plain)
        self.assertFalse(ok)
        self.assertIn("line %d" % (i + 1), " ".join(lines))

    def test_plant_2_one_blob_not_written(self):
        br, bd = self.r1["by_ref"], os.path.join(self.on, "blobs")
        ok, _l = NF.check_br_no_byte_lost(br, self.flagged, self.plain, bd)
        self.assertTrue(ok)                                          # the control
        copy = os.path.join(scratch(), "blobs")
        shutil.copytree(bd, copy)
        e = next(e for e in br["entries"] if e["kind"] == "DECLARE-CHECK")
        os.remove(os.path.join(copy, e["hash"]))
        ok, lines = NF.check_br_no_byte_lost(br, self.flagged, self.plain, copy)
        self.assertFalse(ok)
        self.assertIn("RED", " ".join(lines))
        self.assertIn(e["kind"], " ".join(lines))

    def test_plant_3_one_blob_changed_by_a_byte(self):
        br, bd = self.r1["by_ref"], os.path.join(self.on, "blobs")
        ok, _l = NF.check_br_hashes(self.flagged, bd)
        self.assertTrue(ok)                                          # the control
        copy = os.path.join(scratch(), "blobs")
        shutil.copytree(bd, copy)
        e = next(e for e in br["entries"] if e["cls"] == "STRUCTURE")
        path = os.path.join(copy, e["hash"])
        with open(path, "rb") as fh:
            data = bytearray(fh.read())
        data[0] = data[0] ^ 1
        with open(path, "wb") as fh:
            fh.write(bytes(data))
        ok, lines = NF.check_br_hashes(self.flagged, copy)
        self.assertFalse(ok)
        self.assertIn(e["hash"][:12], " ".join(lines))
        ok, _l = NF.check_br_no_byte_lost(br, self.flagged, self.plain, copy)
        self.assertFalse(ok)                                         # the rebuild from the changed blob differs too

    def test_plant_4_one_row_dropped_from_the_structures_list(self):
        br = self.r1["by_ref"]
        text = read(os.path.join(self.on, "STRUCTURES.tsv"))
        rows, meta = self.r1["cand"]["rows"], self.r1["cand"]["meta"]
        ok, _l = NF.check_br_structures(br, rows, text, meta)
        self.assertTrue(ok)                                          # the control
        ok, lines = NF.check_br_structures(br, rows, "\n".join(text.splitlines()[:-1]) + "\n", meta)
        self.assertFalse(ok)
        self.assertIn(str(CLASSES["STRUCTURE"] - 1), " ".join(lines))          # NOTE[IV-B] one row less than the list (was typed 335)

    def test_plant_6_a_json_object_payload_classed_as_text_reds_the_structures_check(self):
        br = self.r1["by_ref"]
        rows, meta = self.r1["cand"]["rows"], self.r1["cand"]["meta"]
        # the classifier of the first build: DECLARE-CHECK's 72 one-key payloads counted as text, so none is listed
        old = {"entries": [dict(e, cls="TEXT") if e["kind"] == "DECLARE-CHECK" else e for e in br["entries"]], "new_blobs": br["new_blobs"]}
        ok, lines = NF.check_br_structures(old, rows, NF.structures_tsv(old), meta)
        self.assertFalse(ok)
        self.assertIn(str(CLASSES["STRUCTURE"] - STRUCTURES_BY_KIND["DECLARE-CHECK"]), " ".join(lines))                        # NOTE[IV-B] the structures less the 72 (was typed 264)
        # one row alone: a single DECLARE-CHECK entry classed as text
        one = {"entries": [dict(e, cls="TEXT") if e["kind"] == "DECLARE-CHECK" and e["text"] == '{"instance":"chk:op:BIND-DEVICE:0"}' else e for e in br["entries"]], "new_blobs": br["new_blobs"]}
        ok, lines = NF.check_br_structures(one, rows, NF.structures_tsv(one), meta)
        self.assertFalse(ok)
        self.assertIn(str(CLASSES["STRUCTURE"] - 1), " ".join(lines))          # NOTE[IV-B] was typed 335
        ok, _l = NF.check_br_structures(br, rows, NF.structures_tsv(br), meta)
        self.assertTrue(ok)                                          # the control

    def test_plant_7_the_one_key_guard_a_blob_row_with_a_second_key_is_a_structure_and_is_listed(self):
        cand, br = self.r1["cand"], self.r1["by_ref"]
        rows, meta, lines = cand["rows"], cand["meta"], cand["lines"]
        self.assertEqual(NF.guard_count(rows), 0)                    # the control: all 420 blob rows hold exactly the one key content
        ok, ls = NF.check_br_structures(br, rows, NF.structures_tsv(br), meta)
        self.assertTrue(ok)
        self.assertIn("not exactly the one key content: 0", " ".join(ls))
        bd = os.path.join(self.on, "blobs")
        blobs = dict((f, open(os.path.join(bd, f), "rb").read()) for f in os.listdir(bd))
        i = next(k for k, m in enumerate(meta) if m["tag"] == "BLOB")
        rows2, lines2 = list(rows), list(lines)
        p2 = dict(rows[i]["payload"])
        p2["note"] = "a second key"
        rows2[i] = dict(rows[i], payload=p2)
        lines2[i] = lines[i].rstrip("\n").partition("\t")[0] + "\t" + NF.payload_text(p2) + "\n"
        plan2 = NF.by_reference_plan({"rows": rows2, "meta": meta, "lines": lines2}, blobs)
        classes = {}
        for e in plan2["entries"]:
            classes[e["cls"]] = classes.get(e["cls"], 0) + 1
        self.assertEqual(classes, {"BLOB-CONTENT": CLASSES["BLOB-CONTENT"] - 1, "STRUCTURE": CLASSES["STRUCTURE"] + 1})
        self.assertEqual(NF.guard_count(rows2), 1)                   # the count becomes 1
        ok, ls = NF.check_br_structures(plan2, rows2, NF.structures_tsv(plan2), meta)
        self.assertTrue(ok)                                          # it is listed: the listing, the plan and the recount agree
        self.assertIn("lists %d rows" % (CLASSES["STRUCTURE"] + 1), " ".join(ls))          # NOTE[IV-B] was typed 337
        self.assertIn("not exactly the one key content: 1", " ".join(ls))
        ok, ls = NF.check_br_structures(plan2, rows2, NF.structures_tsv(br), meta)
        self.assertFalse(ok)                                         # the old listing no longer equals the recount (one more)
        self.assertIn(str(CLASSES["STRUCTURE"] + 1), " ".join(ls))          # NOTE[IV-B] was typed 337

    def test_plant_5_a_payload_that_is_not_a_json_object_is_refused_and_any_object_is_a_structure(self):
        def cand_for(payload):
            return {"rows": [{"payload": payload, "object": "x"}], "meta": [{"tag": "NAME"}], "lines": ["z.1 z.2 _ _ _ a b c\t" + json.dumps(payload, separators=(",", ":")) + "\n"]}
        for obj in ({"type": "reference"}, {"n": 3}, {"b": True}, {"x": None}):          # an object of one key and one value is a structure whatever the value
            plan = NF.by_reference_plan(cand_for(obj), {})
            self.assertEqual(plan["entries"][0]["cls"], "STRUCTURE")
            self.assertEqual(plan["entries"][0]["leaves"], 1)
        for bad in ("a bare string", 3, ["a", "list"]):
            with self.assertRaises(NF.Refused):
                NF.by_reference_plan(cand_for(bad), {})


if __name__ == "__main__":
    unittest.main()
