# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the Linux a freestanding body hosts; its one writer
# validates the store with a SET of lines and appends them in order or not at all). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-12 — THE STORE APPENDS A HARVEST AND ITS ROWS AS ONE SET
(planning/exec/C9-MAINT-12-THE-STORE-APPENDS-A-HARVEST-AND-ITS-ROWS-AS-ONE-SET.md; mtr's finding at board :6859).

HOST ONLY. No boot, no src, no qemu. Every test runs on a SCRATCH COPY of the store folder; planning/contracts is hashed
before and after the whole module and is never written. The fixtures below are written BY HAND from the landed rows and the
held evidence file (rule 16: a check that reads its own answer cannot fail).

  A1  the path: `store.py --append-batch` appends a HARVEST (rows_stored 2), its two ROW lines and their two GRADE lines as one
      set; --check is green with the totals up by exactly 5 / 2 / 2; the lines land in the order given, byte for byte; a batch
      of one equals `--append`; `--append` is refused on the same lines as before (the defect stays for a single line).
  A2  the plants, each beside the green control: harvest claiming 3 rows, a duplicated ROW, a ROW citing a harvest the batch
      does not define, a bad `file`, an event that is not an object, a last line that fails after good ones (one file and two
      files), the newline rules of the events file, a store file with no final newline. Each is refused and the scratch
      store's bytes are equal before and after.
  A3  the cap, pinned: one write per file (a batch inside one file is one write); the validator's rules are not this unit's.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "tools"))
from contract import store as S  # noqa: E402

STORE = os.path.join(REPO, "planning/contracts")
STORE_PY = os.path.join(REPO, "tools", "contract", "store.py")
USB = "linux-6.8-usb-handover.jsonl"
CLK = "linux-6.8-clock.jsonl"
H2 = "planning/evidence/C9-P3h2-WHAT-THE-STOCK-KERNEL-DOES-FIRST-TO-A-DEVICE-ON-A-BUS-THAT-LOOKS-LIKE-A-PC-SPIKE/"
HID = "H-USB-M12"


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _jsonl_tree(d):
    """Hash of every store file (the *.jsonl files) in a folder; a folder beside them is not a store file."""
    return {f: hashlib.sha256(_read(os.path.join(d, f))).hexdigest() for f in sorted(os.listdir(d)) if f.endswith(".jsonl")}


def harvest(rows=2, hid=HID):
    return {"ev": "HARVEST", "id": hid, "families": ["LX68-USB"], "head": "sonnet-5-5", "effort": None, "day": "2026-10-10",
            "rows": rows, "rows_stored": rows, "self_counted_tokens": 1000, "meter_total": 2000,
            "meter_mapping": "UNVERIFIED MAPPING: a fixture of C9-MAINT-12", "grades": {"CONFIRMED": 2, "REFUTED": 0, "UNTESTED": 0},
            "note": "a fixture batch; the café note keeps the non-ASCII byte path honest"}


def row(n, hid=HID):
    return {"ev": "ROW", "id": "LX68-USB-M12R%d" % n, "family": "LX68-USB",
            "source": {"kind": "KERNEL", "tree": "linux-v6.8-upstream", "file": "drivers/usb/host/pci-quirks.c", "lines": "1296-1297"},
            "path": "DECLARE_PCI_FIXUP_CLASS_FINAL -> quirk_usb_early_handoff", "act": "Registered as a final header fixup.",
            "condition": "Final header-fixup phase.", "prediction": "Serial shows the fixup took N usecs.",
            "check": {"kind": "line_present", "regex": "quirk_usb_early_handoff\\+0x0/0x190 took [0-9]+ usecs"},
            "provenance": {"class": "MODEL-READ", "head": "sonnet-5-5", "harvest": hid}, "nondeterministic": False, "note": ""}


def grade(n, g="CONFIRMED"):
    return {"ev": "GRADE", "row": "LX68-USB-M12R%d" % n, "against": "C9-P3h2", "grade": g,
            "record": {"path": H2 + "raw-q2-serial.txt", "line": 318, "quote": "quirk_usb_early_handoff+0x0/0x190 took"},
            "also": [], "day": "2026-10-10", "graded_by": "MODEL", "head": "sonnet-5-5", "unreviewed": True,
            "strength": None, "note": "fixture"}


def the_set(rows=2, hid=HID):
    """The harvest, row 1, its grade, row 2, its grade (a row before its grade, as the validator reads in file order)."""
    return [harvest(rows, hid), row(1, hid), grade(1), row(2, hid), grade(2)]


def batch_lines(events, file=USB):
    return [json.dumps({"file": file, "event": e}) for e in events]


class _Scratch(unittest.TestCase):
    """A scratch copy of the store's *.jsonl files in a temp folder; nothing here touches the tree."""

    @classmethod
    def setUpClass(cls):
        cls.real_before = _jsonl_tree(STORE)

    @classmethod
    def tearDownClass(cls):
        assert _jsonl_tree(STORE) == cls.real_before, "a test wrote planning/contracts"

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m12-")
        self.copy = os.path.join(self.tmp, "contracts")
        self.reset()

    def reset(self):
        shutil.rmtree(self.copy, ignore_errors=True)
        os.makedirs(self.copy)
        for f in os.listdir(STORE):
            if f.endswith(".jsonl"):
                shutil.copy2(os.path.join(STORE, f), os.path.join(self.copy, f))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def path(self, fn):
        return os.path.join(self.copy, fn)

    def events_file(self, lines, text=None, name="events.jsonl"):
        p = os.path.join(self.tmp, name)
        with open(p, "wb") as fh:
            fh.write((text if text is not None else "\n".join(lines) + "\n").encode("utf-8"))
        return p

    def run_batch(self, lines, text=None):
        p = self.events_file(lines, text)
        r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append-batch", p],
                           capture_output=True, text=True, cwd=REPO)
        return r

    def check(self):
        return subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--check"],
                              capture_output=True, text=True, cwd=REPO)

    def refused_and_unwritten(self, lines, text=None, expect=()):
        """The plant helper: the batch is refused (rc 1, NOT APPENDED, each expected string printed) and the scratch
        store's bytes are equal before and after."""
        before = _jsonl_tree(self.copy)
        r = self.run_batch(lines, text)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("NOT APPENDED", r.stdout)
        for e in expect:
            self.assertIn(e, r.stdout)
        self.assertEqual(_jsonl_tree(self.copy), before, "a refused batch wrote something")
        return r

    def control_passes(self, lines):
        """The green control beside a plant: the unmodified set, on a fresh scratch copy, appends and the store is green."""
        self.reset()
        r = self.run_batch(lines)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = self.check()
        self.assertEqual(c.returncode, 0, c.stdout)
        self.assertIn("CHECK GREEN", c.stdout)
        self.reset()


class TestA1ThePath(_Scratch):
    def totals(self):
        c = self.check()
        self.assertEqual(c.returncode, 0, c.stdout)
        # "CHECK GREEN: 4 file(s), N event(s), R row(s), G grade(s); every rule holds"
        words = c.stdout.replace(",", " ").replace(";", " ").split()
        return {w2: int(w1) for w1, w2 in zip(words, words[1:]) if w1.isdigit()}

    def test_a1a_the_harvest_its_rows_and_their_grades_append_as_one_set_and_check_is_green(self):
        before = self.totals()
        r = self.run_batch(batch_lines(the_set()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("APPENDED 5 line(s) to 1 file(s): " + USB, r.stdout)
        after = self.totals()
        self.assertEqual(after["event(s)"] - before["event(s)"], 5)
        self.assertEqual(after["row(s)"] - before["row(s)"], 2)
        self.assertEqual(after["grade(s)"] - before["grade(s)"], 2)
        cost = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--cost"],
                              capture_output=True, text=True, cwd=REPO)
        self.assertIn(HID, cost.stdout)

    def test_a1b_the_lines_land_in_the_order_given_byte_for_byte(self):
        evs = the_set()
        before = _read(self.path(USB))
        r = self.run_batch(batch_lines(evs))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        want = b"".join((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8") for e in evs)
        self.assertEqual(_read(self.path(USB)), before + want)
        self.assertIn("café".encode("utf-8"), want)
        self.assertEqual(want.count(b"\n"), 5)

    def test_a1b2_two_files_each_receive_their_lines_in_batch_order(self):
        evs = the_set()
        lines = batch_lines(evs[:1], CLK) + batch_lines(evs[1:], USB)
        b_clk, b_usb = _read(self.path(CLK)), _read(self.path(USB))
        r = self.run_batch(lines)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        enc = lambda es: b"".join((json.dumps(e, ensure_ascii=False) + "\n").encode("utf-8") for e in es)  # noqa: E731
        self.assertEqual(_read(self.path(CLK)), b_clk + enc(evs[:1]))
        self.assertEqual(_read(self.path(USB)), b_usb + enc(evs[1:]))
        self.assertIn("APPENDED 5 line(s) to 2 file(s): " + CLK + ", " + USB, r.stdout)
        self.assertEqual(self.check().returncode, 0)

    def test_a1c_append_still_prints_appended_and_is_refused_on_the_same_lines_as_before(self):
        # the single line: a lawful GRADE-shaped event of an existing row appends exactly one line, as before
        one = dict(grade(1), row="LX68-USB-R1", against="C9-M12-fixture", grade="CONFIRMED")
        r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append", USB, json.dumps(one)],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("APPENDED one line to", r.stdout)
        self.reset()
        # the defect STAYS for a single line, with the same words: the harvest alone, and the row alone, are refused
        before = _jsonl_tree(self.copy)
        for ev, words in ((harvest(), "rows_stored is 2 but 0 ROW events cite harvest " + HID),
                          (row(1), "which no HARVEST line defines")):
            r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append", USB, json.dumps(ev)],
                               capture_output=True, text=True, cwd=REPO)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn(words, r.stdout)
            self.assertIn("NOT APPENDED", r.stdout)
            self.assertEqual(_jsonl_tree(self.copy), before)

    def test_a1d_a_batch_of_one_equals_append_event_in_result_and_bytes(self):
        good = dict(grade(1), row="LX68-USB-R1", against="C9-M12-fixture")
        bad = dict(good, grade="PARTIAL")
        loosening = dict(good, against="C9-P3h2", grade="UNTESTED", record=None, strength=None)
        for ev in (good, bad, loosening, harvest(), row(1)):
            self.reset()
            a = S.append_event(self.path(USB), ev, self.copy, REPO)
            bytes_a = _jsonl_tree(self.copy)
            self.reset()
            b = S.append_events([(self.path(USB), ev)], self.copy, REPO)
            self.assertEqual([str(p) for p in a], [str(p) for p in b])
            self.assertEqual(bytes_a, _jsonl_tree(self.copy))
        self.assertEqual([str(p) for p in S.append_event(self.path(USB), good, self.copy, REPO)], [])

    def test_a3_one_write_per_file_a_batch_inside_one_file_is_one_write(self):
        real_writes = []
        real_open = open

        def spy(path, mode="r", *a, **k):
            if "a" in mode and str(path).startswith(self.copy):
                real_writes.append(os.path.basename(str(path)))
            return real_open(path, mode, *a, **k)

        evs = the_set()
        S.open = spy
        try:
            self.assertEqual(S.append_events([(self.path(USB), e) for e in evs], self.copy, REPO), [])
            self.assertEqual(real_writes, [USB])           # five lines, one write to one file
            real_writes.clear()
            self.reset()
            pairs = [(self.path(CLK), evs[0])] + [(self.path(USB), e) for e in evs[1:]]
            self.assertEqual(S.append_events(pairs, self.copy, REPO), [])
            self.assertEqual(real_writes, [CLK, USB])      # two files, two writes, in the order the files first appear
        finally:
            del S.open


class TestA2ThePlants(_Scratch):
    """Each plant runs once on the real tool; each sits beside the green control (the same set, unmodified)."""

    def test_plant_the_harvest_claims_three_rows_over_two(self):
        self.control_passes(batch_lines(the_set(2)))
        r = self.refused_and_unwritten(batch_lines(the_set(3)[:1] + the_set(2)[1:]), expect=("rows_stored is 3 but 2 ROW events cite harvest " + HID,))
        self.assertIn("HARVEST", r.stdout)

    def test_plant_the_harvest_claims_zero_rows_over_two(self):
        self.refused_and_unwritten(batch_lines([harvest(0)] + the_set()[1:]), expect=("rows_stored is 0 but 2 ROW events cite harvest " + HID,))

    def test_plant_a_row_is_duplicated(self):
        evs = the_set()
        self.control_passes(batch_lines(evs))
        dup = evs[:2] + [evs[1]] + evs[2:]
        # the harvest then counts 2 rows but the duplicate is refused first by its id
        self.refused_and_unwritten(batch_lines(dup), expect=("DUPLICATE-ID", "LX68-USB-M12R1 already defined"))

    def test_plant_a_row_cites_a_harvest_the_batch_does_not_define(self):
        evs = the_set()
        self.control_passes(batch_lines(evs))
        self.refused_and_unwritten(batch_lines(evs[1:]), expect=("the row cites harvest %r, which no HARVEST line defines" % HID,))
        # the harvest the batch does define is under another id: the rows still cite one that nothing defines
        other = [harvest(2, "H-USB-OTHER")] + evs[1:]
        r = self.refused_and_unwritten(batch_lines(other), expect=("which no HARVEST line defines", "rows_stored is 2 but 0 ROW events cite harvest H-USB-OTHER"))
        self.assertIn(HID, r.stdout)

    def test_plant_a_file_that_is_not_a_store_file_names_the_line(self):
        evs = the_set()
        for bad_file in ("notes.txt", "../escape.jsonl", "sub/x.jsonl", "sub\\x.jsonl", "", ".jsonl", ".hidden.jsonl", 5, None, ["a.jsonl"]):
            good = batch_lines(evs)
            lines = good[:2] + [json.dumps({"file": bad_file, "event": evs[2]})] + good[3:]
            r = self.refused_and_unwritten(lines, expect=("events.jsonl:3:", "is not a bare store file name"))
            self.assertNotIn("events.jsonl:2:", r.stdout)
        # a line with the wrong keys, and one with a missing file key
        lines = batch_lines(evs)
        lines[3] = json.dumps({"file": USB})
        self.refused_and_unwritten(lines, expect=("events.jsonl:4:", "exactly the keys file and event"))
        lines[3] = json.dumps({"file": USB, "event": evs[3], "extra": 1})
        self.refused_and_unwritten(lines, expect=("events.jsonl:4:", "exactly the keys file and event"))

    def test_plant_an_event_that_is_not_an_object_names_the_line(self):
        evs = the_set()
        for bad_event in ([1, 2], "a string", None, 7, True):
            lines = batch_lines(evs)
            lines[1] = json.dumps({"file": USB, "event": bad_event})
            self.refused_and_unwritten(lines, expect=("events.jsonl:2:", "event is not a JSON object"))
        lines = batch_lines(evs)
        lines[4] = "[1, 2]"
        self.refused_and_unwritten(lines, expect=("events.jsonl:5:", "exactly the keys file and event"))
        lines[4] = "{not json"
        self.refused_and_unwritten(lines, expect=("events.jsonl:5:", "not JSON"))

    def test_plant_a_last_line_fails_after_good_lines_all_or_none(self):
        evs = the_set()
        self.control_passes(batch_lines(evs))
        last_bad = evs[:-1] + [grade(2, "PARTIAL")]
        self.refused_and_unwritten(batch_lines(last_bad), expect=("GRADE-VOCAB", "PARTIAL"))
        # two files: the harvest into the clock file is good, the last line bad in the usb file: NEITHER file is written
        lines = batch_lines(last_bad[:1], CLK) + batch_lines(last_bad[1:], USB)
        self.refused_and_unwritten(lines, expect=("GRADE-VOCAB",))
        self.control_passes(batch_lines(evs[:1], CLK) + batch_lines(evs[1:], USB))

    def test_plant_a_good_batch_with_a_rule_the_validator_holds_other_than_the_harvest_pair(self):
        # a ROW with no PIN for its family (a new family file with no PIN line): the same validator, refused whole
        evs = the_set()
        stray = dict(evs[1], family="LX68-ZZZ", id="LX68-ZZZ-M12R1")
        stray["provenance"] = {"class": "HAND"}
        self.refused_and_unwritten(batch_lines(evs) + batch_lines([stray], "linux-6.8-zzz.jsonl"), expect=("PIN-FIRST",))
        self.assertFalse(os.path.exists(self.path("linux-6.8-zzz.jsonl")))

    def test_the_events_file_newline_rules(self):
        evs = the_set()
        lines = batch_lines(evs)
        # control: the final newline present
        self.control_passes(lines)
        # a last line with no newline is read as a whole line and the set lands
        r = self.run_batch(lines, text="\n".join(lines))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("APPENDED 5 line(s)", r.stdout)
        self.assertEqual(self.check().returncode, 0)
        self.reset()
        # a trailing blank line is refused, naming it; so is a blank line inside; so is an empty file
        self.refused_and_unwritten(lines, text="\n".join(lines) + "\n\n", expect=("events.jsonl:6:", "a blank line"))
        self.refused_and_unwritten(lines, text="\n".join(lines[:2] + [""] + lines[2:]) + "\n", expect=("events.jsonl:3:", "a blank line"))
        self.refused_and_unwritten(lines, text="", expect=("the events file holds no lines",))
        self.refused_and_unwritten(lines, text="\n", expect=("events.jsonl:1:", "a blank line"))

    def test_an_events_file_that_is_not_utf8_or_is_missing_is_refused(self):
        p = os.path.join(self.tmp, "bad.jsonl")
        with open(p, "wb") as fh:
            fh.write(b'{"file": "x.jsonl", "event": {"a": "\xff"}}\n')
        before = _jsonl_tree(self.copy)
        r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append-batch", p],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not UTF-8", r.stdout)
        r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append-batch",
                            os.path.join(self.tmp, "no-such.jsonl")], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 1)
        self.assertIn("cannot read the events file", r.stdout)
        self.assertEqual(_jsonl_tree(self.copy), before)

    def test_a_store_file_with_no_final_newline_is_refused_as_before(self):
        evs = the_set()
        self.control_passes(batch_lines(evs))
        with open(self.path(USB), "rb") as fh:
            data = fh.read()
        with open(self.path(USB), "wb") as fh:
            fh.write(data[:-1])
        self.refused_and_unwritten(batch_lines(evs), expect=("PARSE", "does not end with a newline; refusing to append"))
        # the same refusal when the bad file is the SECOND file of a two-file batch
        lines = batch_lines(evs[:1], CLK) + batch_lines(evs[1:], USB)
        self.refused_and_unwritten(lines, expect=("PARSE", USB))

    def test_library_refusals_an_empty_set_and_two_files_of_one_name(self):
        before = _jsonl_tree(self.copy)
        r = S.append_events([], self.copy, REPO)
        self.assertEqual([p.rule for p in r], ["BATCH"])
        other = os.path.join(self.tmp, "elsewhere")
        os.makedirs(other)
        r = S.append_events([(self.path(USB), harvest()), (os.path.join(other, USB), row(1))], self.copy, REPO)
        self.assertEqual([p.rule for p in r], ["PARSE"])
        self.assertIn("two different files of this name", str(r[0]))
        self.assertEqual(_jsonl_tree(self.copy), before)
        self.assertEqual(os.listdir(other), [])

    def test_the_two_writers_are_not_given_together(self):
        p = self.events_file(batch_lines(the_set()))
        r = subprocess.run([sys.executable, STORE_PY, "--store", self.copy, "--root", REPO, "--no-git", "--append-batch", p,
                            "--append", USB, json.dumps(harvest())], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 2)
        self.assertIn("two writers", r.stdout)


class TestA3TheRealStoreIsNotTouched(unittest.TestCase):
    def test_the_real_store_files_hold_no_fixture_id(self):
        # the plants run on scratch copies; none of this module's ids is in the landed store (the class hash above also holds)
        for f in os.listdir(STORE):
            if f.endswith(".jsonl"):
                text = _read(os.path.join(STORE, f)).decode("utf-8")
                self.assertNotIn("M12R", text)
                self.assertNotIn(HID, text)

    def test_the_tool_text_states_the_cap(self):
        src = _read(STORE_PY).decode("utf-8")
        self.assertIn("a crash between two", src)
        self.assertIn("one write per file", src)
        r = subprocess.run([sys.executable, STORE_PY, "--help"], capture_output=True, text=True, cwd=REPO)
        self.assertIn("--append-batch", r.stdout)
        self.assertIn("leaves a prefix", " ".join(r.stdout.split()))


if __name__ == "__main__":
    unittest.main()
