# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the Linux a freestanding body hosts, folded into a
# current view by a script). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP1 — THE CONTRACT STORE HAS A ROW SHAPE AND A PLACE, AND THE FOUR TRIAL ROUNDS' 78 ROWS ARE ITS SEED
(planning/exec/C9-IP1-THE-CONTRACT-STORE-HAS-A-ROW-SHAPE-AND-THE-TRIAL-ROUNDS-AS-SEED.md; design/74 part P1).

HOST ONLY. No boot, no src, no qemu. The expected values below are written BY HAND from the filed reports and the
held evidence files; none is read back from the tool (rule 16: a check that reads its own answer cannot fail).

  A1  the shape and the validator: every rule holds on the landed store (planning/contracts), and the tool's
      --check / --view / --cost run and write nothing.
  A2  the seed folded: 79 ROW events (the 78 report rows and the F3 split child), 99 GRADE events, 4 HARVEST events
      carrying both meters; no REFUTED anywhere; the six mis-cut round-4 rows stored UNTESTED with the plan's note.
  A3  the validator CAN FAIL: each plant runs on a scratch copy of the store and prints red with the rule named; the
      green control runs beside it. The append-only plants run in a scratch git repository.
  A4  the NO SWEEP reaches the rows: planning/evidence/C9-NO-SWEEP/nosweep.py contract:<regex>, and its selftest's
      two new controls beside the existing seven.
"""
import ast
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

STORE = os.path.join(REPO, "planning", "contracts")
STORE_PY = os.path.join(REPO, "tools", "contract", "store.py")
NOSWEEP = os.path.join(REPO, "planning", "evidence", "C9-NO-SWEEP", "nosweep.py")
J0 = "planning/evidence/C9-P3j0-THE-8254-IS-STAMPED-ON-THE-GUESTS-CLOCK/"
H2 = "planning/evidence/C9-P3h2-WHAT-THE-STOCK-KERNEL-DOES-FIRST-TO-A-DEVICE-ON-A-BUS-THAT-LOOKS-LIKE-A-PC-SPIKE/"
H1 = "planning/evidence/C9-P3h1-WHAT-THE-STOCK-KERNEL-DOES-FIRST-TO-A-DEVICE-SPIKE/"
PF = "planning/evidence/C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK/"
MISCUT = ("MIS-CUT by the run's own text: graded REFUTED in the report; the source's sanity gate explains it; "
          "a corrected row is owed by the review pass")

CLK_IDS = ["LX68-CLK-R%d" % i for i in range(1, 19)] + ["LX68-CLK-R4B"]
USB_IDS = ["LX68-USB-R%d" % i for i in range(1, 21)]
PIC_IDS = ["LX68-PIC-R%d" % i for i in range(1, 21)]
PCI_IDS = ["LX68-PCI-E%d" % i for i in range(1, 21)]


def _read(path, mode="rb"):
    with open(path, mode) as fh:
        return fh.read()


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _tree_sha(d):
    # C9-MAINT-13: a FOLDER beside the store files (a data folder inside planning/contracts) is not a store file and is not hashed as one
    return {f: _sha(os.path.join(d, f)) for f in sorted(os.listdir(d)) if os.path.isfile(os.path.join(d, f))}


def _run_store(*args, store_dir=None):
    cmd = [sys.executable, STORE_PY] + list(args)
    if store_dir:
        cmd += ["--store", store_dir, "--root", REPO]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)


def _by_id(store):
    return {f["id"]: f for f in S.fold(store)}


def _events(store, kind):
    return [e for _f, _l, e in store.events if e.get("ev") == kind]


def _red(problems, rule, needle=None):
    """True when some violation names `rule` (and, when given, its message contains `needle`)."""
    return any(p.rule == rule and (needle is None or needle in p.msg) for p in problems)


class _Scratch(unittest.TestCase):
    """A scratch copy of the REAL store in a temp folder; plants mutate the copy and never the tree."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ip1-plant-")
        self.copy = os.path.join(self.tmp, "contracts")
        self.reset()

    def reset(self):
        """A fresh scratch copy of the real store (several plants in one test each start from the real store)."""
        shutil.rmtree(self.copy, ignore_errors=True)
        os.makedirs(self.copy)
        for f in os.listdir(STORE):
            if f.endswith(".jsonl"):
                shutil.copy2(os.path.join(STORE, f), os.path.join(self.copy, f))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lines(self, fn):
        with open(os.path.join(self.copy, fn), encoding="utf-8") as fh:
            return fh.read().split("\n")[:-1]

    def write(self, fn, lines):
        with open(os.path.join(self.copy, fn), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    def check(self, git=False):
        return S.validate(S.Store(self.copy, REPO).load(), git=git)

    def find(self, fn, pred):
        """(index, parsed) of the first line of `fn` whose object satisfies pred."""
        for i, ln in enumerate(self.lines(fn)):
            ev = json.loads(ln)
            if pred(ev):
                return i, ev
        raise AssertionError("no such line in " + fn)

    def mutate(self, fn, pred, change):
        i, ev = self.find(fn, pred)
        ls = self.lines(fn)
        new = change(ev)
        if new is None:
            del ls[i]
        else:
            ls[i] = json.dumps(new, ensure_ascii=False)
        self.write(fn, ls)
        return i + 1


# ======================================================================================================================
# A1 + A2 — the real store: the validator is green and the seed is what the reports say, by hand
# ======================================================================================================================
class TestRealStore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = S.load()
        cls.fold = _by_id(cls.store)

    def test_a1_the_landed_store_passes_every_rule(self):
        problems = S.validate(self.store, git=True)
        self.assertEqual([str(p) for p in problems], [])

    # C9-IP5 RE-MINT 1 (plan section 1 ruling (1), A8): THE PINS GUARD THE SEED, NOT A TOTAL. A store that is append-only and grows per
    # unit has no fixed total; the property is that THE SEED IS UNMOVED. The seed = the four family files as landed by C9-IP1 at
    # 045473998f44474356714dbe2e0ef200085ab222 (mgr :6807). Every constant below was computed by hand from `git show 045473998:<file>`.
    SEED_FILES = {"linux-6.8-clock.jsonl": (40, "d2b7651ce88d34d6127f9b6fee18ab53c9e6c23ab2c55cf0c4465d0b6d0e8c47"),
                  "linux-6.8-pci-direct.jsonl": (62, "9651175b87eb4c20ff6b8c9aedf569609d3fb8064cda9a279005ca4d617e6d78"),
                  "linux-6.8-pic-i8259.jsonl": (42, "8e35d669d1066cb573b91a4acf38b291896af618df8696de20e128d9fb68d483"),
                  "linux-6.8-usb-handover.jsonl": (42, "5ac948f1a4da0bca6acf31961317b2025902933e4619a54e9ece70addbb585da")}
    SEED_COUNTS = {"PIN": 4, "ROW": 79, "GRADE": 99, "HARVEST": 4}      # AT LEAST these; 186 events in all
    SEED_VIEW_SHA = "55c90f7d845f7c33d3a45ae72c71590150b21b5da8aaf63c8c70d40755a0426b"   # the 79 folded view lines of the seed rows

    @staticmethod
    def seed_unmoved(store_dir, root=None):
        """The failures (empty = the seed is unmoved) of the store at store_dir: each seed file present with its first N lines
        hash-equal to the landed seed's; the counts at least the seed's; the folded view of the seed rows hash-equal to the seed's."""
        T = TestRealStore
        out = []
        seed_ids = set()
        for fn, (n, sha) in sorted(T.SEED_FILES.items()):
            path = os.path.join(store_dir, fn)
            if not os.path.isfile(path):
                out.append("%s: a seed file is missing" % fn)
                continue
            with open(path, "rb") as fh:
                raw = fh.read()
            first = b"".join(raw.splitlines(keepends=True)[:n])
            for ln in first.splitlines():
                try:
                    ev = json.loads(ln)
                except ValueError:
                    continue
                if isinstance(ev, dict) and ev.get("ev") == "ROW":
                    seed_ids.add(ev.get("id"))
            if first.count(b"\n") != n:
                out.append("%s: fewer than the seed's %d lines (truncated)" % (fn, n))
            elif hashlib.sha256(first).hexdigest() != sha:
                out.append("%s: the first %d lines are not the seed's (a seed line edited, removed, moved or the file replaced)" % (fn, n))
        st = S.Store(store_dir, root or REPO).load()
        for kind, least in sorted(T.SEED_COUNTS.items()):
            have = sum(1 for _f, _l, e in st.events if e.get("ev") == kind)
            if have < least:
                out.append("%s events: %d, fewer than the seed's %d" % (kind, have, least))
        if len(st.events) < 186:
            out.append("events: %d, fewer than the seed's 186" % len(st.events))
        view = [ln for ln in S.view_lines(st) if ln.split(" ", 1)[0] in seed_ids]
        if hashlib.sha256("\n".join(view).encode()).hexdigest() != T.SEED_VIEW_SHA:
            out.append("the folded view of the seed rows is not the seed's (%d lines)" % len(view))
        return out

    @staticmethod
    def seed_prefix(dest):
        """C9-IP5 RE-MINT 2: write the SEED PREFIX of the real store into dest (created): each family file cut at the seed's line count
        (SEED_FILES, the pin's own constants). The whole-store tests below run on this copy, so growth of the store cannot move them."""
        os.makedirs(dest, exist_ok=True)
        for fn, (n, _sha) in sorted(TestRealStore.SEED_FILES.items()):
            with open(os.path.join(STORE, fn), "rb") as fh:
                raw = fh.read()
            with open(os.path.join(dest, fn), "wb") as out:
                out.write(b"".join(raw.splitlines(keepends=True)[:n]))

    @staticmethod
    def seed_store():
        """C9-MAINT-13: the SEED PREFIX of the real store, loaded (the temporary copy is removed): the one input of every test below that
        asserts a SEED fact, so a new family file, a hand grade on a seed row or a guarded successor row cannot move it."""
        d = tempfile.mkdtemp(prefix="ip1-seed-")
        try:
            TestRealStore.seed_prefix(d)
            return S.Store(d, REPO).load()
        finally:
            shutil.rmtree(d, ignore_errors=True)

    @staticmethod
    def after_seed(store):
        """C9-MAINT-14: the events of `store` that are NOT the seed's: every line of a seed file past the seed's line count, and every line of
        any other file. The grade events a later review appends to the seed's rows are read here, as GRADE events after the seed, and never
        as part of the seed's fold."""
        seed_n = {fn: n for fn, (n, _sha) in TestRealStore.SEED_FILES.items()}
        return [(f, l, e) for f, l, e in store.events if not (f in seed_n and l <= seed_n[f])]

    def test_a1_the_store_folder_is_planning_contracts_and_the_seed_is_unmoved(self):
        # C9-MAINT-13: the pin reads the SEED PREFIX (each family file's first N lines, N = the seed's own line count), not the store's
        # whole fold: a new family file, a hand grade on a seed row and a guarded successor row (lawful growth) leave it green; an edit
        # of a seed line (edited, removed, moved, replaced) reds it. The folder, the seed files and the README are asserted as before.
        self.assertTrue(STORE.endswith(os.path.join("planning", "contracts")))
        self.assertTrue(set(self.SEED_FILES) <= set(S.Store(STORE, REPO).files), S.Store(STORE, REPO).files)
        self.assertTrue(os.path.isfile(os.path.join(STORE, "README.md")))
        d = tempfile.mkdtemp(prefix="ip1-seed-")
        try:
            TestRealStore.seed_prefix(d)
            self.assertEqual(self.seed_unmoved(d), [])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a2_event_counts_are_at_least_the_seeds(self):
        for kind, least in self.SEED_COUNTS.items():
            self.assertGreaterEqual(len(_events(self.store, kind)), least, kind)   # seed: 79 report rows + the F3 split child; 99 grades
        self.assertGreaterEqual(len(self.store.events), 186)

    def test_a2_every_report_row_is_present_once_and_the_split_child_is_the_only_extra(self):
        d = tempfile.mkdtemp(prefix="ip1-seed-")                       # RE-MINT 2: the same assertions on the SEED PREFIX
        try:
            TestRealStore.seed_prefix(d)
            seed = S.Store(d, REPO).load()
            ids = [e["id"] for e in _events(seed, "ROW")]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(sorted(ids), sorted(CLK_IDS + USB_IDS + PIC_IDS + PCI_IDS))
            report_rows = [i for i in ids if i != "LX68-CLK-R4B"]
            self.assertEqual(len(report_rows), 78)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a2_the_prediction_is_the_reports_text_verbatim(self):
        by = {e["id"]: e for e in _events(self.store, "ROW")}
        self.assertEqual(by["LX68-CLK-R14"]["prediction"], "broken timer -> [0.000000]; corrected timer -> small nonzero 1 ms multiples")
        self.assertTrue(by["LX68-CLK-R3"]["prediction"].startswith("the first PIT exit is a port-0x61 READ immediately followed by a 0x61 WRITE"))
        self.assertEqual(by["LX68-CLK-R3"]["act"], "quick_pit writes 0x61 = (in(0x61) & ~2) | 1, then 0x43 = 0xb0, then 0x42 = 0xff twice")
        self.assertEqual(by["LX68-USB-R10"]["prediction"], "Control dword after = (before & mask) | 0xE0000000.")
        self.assertEqual(by["LX68-PIC-R7"]["prediction"], "outb(ISA_IRQ_VECTOR(8), 0xA1) - slave vectors to 0x28+")
        self.assertEqual(by["LX68-PCI-E1"]["prediction"], "Port 0xCFB written as 0x01 (pre-gate)")
        self.assertEqual(by["LX68-CLK-R4B"]["prediction"], "The extra 2 are NOT explained by the three fetched files: UNTESTED exact count.")

    def test_a2_act_condition_and_prediction_are_substrings_of_the_filed_report(self):
        seed = os.path.join(REPO, "planning", "evidence", "C9-DESIGN74-SEED")
        files = {"LX68-CLK": "trial-scenario1-clock-path-linux-v6.8.txt", "LX68-USB": "trial-scenario2-usb-handover-linux-v6.8.txt",
                 "LX68-PIC": "trial-round3-haiku-i8259-extracted-rows-linux-v6.8.txt",
                 "LX68-PCI": "trial-round4-haiku-pci-direct-extraction-table-linux-v6.8.txt"}
        text = {k: _read(os.path.join(seed, v), "r") for k, v in files.items()}
        d = tempfile.mkdtemp(prefix="ip1-seed-")                       # RE-MINT 2: the same assertions on the SEED PREFIX
        try:
            TestRealStore.seed_prefix(d)
            seed_store = S.Store(d, REPO).load()
            for e in _events(seed_store, "ROW"):
                for field in ("act", "condition", "prediction"):
                    self.assertIn(e[field], text[e["family"]], "%s.%s is not the filed report's text" % (e["id"], field))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_a2_stored_grades_by_family_by_hand(self):
        # C9-MAINT-13: the seed's tallies are asserted on the SEED PREFIX; on the real store (any size) the size-independent property is
        # that a seed row's grade never loosens (CONFIRMED stays CONFIRMED or becomes REFUTED, never UNTESTED: the store's own rule)
        seed = TestRealStore.seed_store()
        sfold = _by_id(seed)
        real = _by_id(S.Store(STORE, REPO).load())
        for i, f in sfold.items():
            self.assertIn(i, real, i)
            if f["grade"] == "CONFIRMED":
                self.assertIn(real[i]["grade"], ("CONFIRMED", "REFUTED"), i)

        def tally(ids):
            c = {"CONFIRMED": 0, "UNTESTED": 0, "REFUTED": 0}
            for i in ids:
                c[sfold[i]["grade"]] += 1
            return c
        self.assertEqual(tally(CLK_IDS), {"CONFIRMED": 16, "UNTESTED": 3, "REFUTED": 0})
        self.assertEqual(tally(USB_IDS), {"CONFIRMED": 15, "UNTESTED": 5, "REFUTED": 0})
        self.assertEqual(tally(PIC_IDS), {"CONFIRMED": 10, "UNTESTED": 10, "REFUTED": 0})
        self.assertEqual(tally(PCI_IDS), {"CONFIRMED": 15, "UNTESTED": 5, "REFUTED": 0})
        events = _events(seed, "GRADE")
        self.assertEqual(sum(1 for e in events if e["grade"] == "CONFIRMED"), 61)
        self.assertEqual(sum(1 for e in events if e["grade"] == "UNTESTED"), 38)
        self.assertEqual(sum(1 for e in events if e["grade"] == "REFUTED"), 0)

    def test_a2_the_untested_rows_are_the_ones_the_reports_name(self):
        d = tempfile.mkdtemp(prefix="ip1-seed-")                       # RE-MINT 2: the same assertion on the SEED PREFIX
        try:
            TestRealStore.seed_prefix(d)
            seed_fold = _by_id(S.Store(d, REPO).load())
        finally:
            shutil.rmtree(d, ignore_errors=True)
        untested = sorted(i for i, f in seed_fold.items() if f["grade"] == "UNTESTED")
        expected = (["LX68-CLK-R16", "LX68-CLK-R17", "LX68-CLK-R4B"]
                    + ["LX68-USB-R%d" % i for i in (9, 10, 11, 19, 20)]
                    + ["LX68-PIC-R%d" % i for i in (10, 12, 13, 14, 15, 16, 17, 18, 19, 20)]
                    + ["LX68-PCI-E%d" % i for i in (7, 10, 13, 16, 18)])
        self.assertEqual(untested, sorted(expected))

    def test_a2_scenario_1_r4_is_split_into_a_confirmed_floor_and_an_untested_count(self):
        r4, r4b = self.fold["LX68-CLK-R4"], self.fold["LX68-CLK-R4B"]
        self.assertEqual((r4["grade"], r4b["grade"]), ("CONFIRMED", "UNTESTED"))
        self.assertEqual(r4["row"]["source"], r4b["row"]["source"])
        self.assertEqual(r4["row"]["check"], {"kind": "count_between", "class": "PIT-OUT", "lo": 16, "hi": None})
        self.assertIsNone(r4b["row"]["check"])

    def test_a2_strengths_by_hand(self):
        self.assertEqual(self.fold["LX68-CLK-R15"]["strength"], "WEAK")
        self.assertEqual(self.fold["LX68-USB-R3"]["strength"], "WEAK")
        for i in ("LX68-CLK-R2", "LX68-CLK-R5", "LX68-CLK-R18", "LX68-USB-R2", "LX68-USB-R4"):
            self.assertEqual(self.fold[i]["strength"], "INDIRECT", i)
        for i in ("LX68-CLK-R14", "LX68-USB-R17", "LX68-USB-R1"):
            self.assertIsNone(self.fold[i]["strength"], i)

    def test_a2_the_known_fault_row_r14_is_the_stamp_check_with_its_guard(self):
        f = self.fold["LX68-CLK-R14"]
        self.assertEqual(f["grade"], "CONFIRMED")
        self.assertEqual(f["record"]["path"], J0 + "raw-unitfl-serial.txt")
        self.assertEqual(f["record"]["line"], 187)
        self.assertIn("0.354000] tsc: Unable to calibrate against PIT", f["record"]["quote"])
        self.assertEqual(f["row"]["check"], {"kind": "stamp_min", "regex": "tsc: Unable to calibrate against PIT",
                                             "seconds": 0.001, "when": {"irq_delivered_min": 1}})
        self.assertEqual(f["row"]["source"]["file"], "arch/x86/kernel/tsc.c")

    def test_a2_the_lpj_row_is_marked_a_draw_and_it_is_the_only_one(self):
        # C9-MAINT-14 RE-MINT 2 (F4): the SEED PREFIX holds exactly one draw row, the lpj row. A harvest appends draw rows of its own
        # (allocator addresses, counts, timings), so the live fold of the whole store has many; the rows appended AFTER the seed are checked
        # as rows: each draw row carries `nondeterministic` true AND a non-empty note naming the draw (a draw with no stated reason is a row
        # whose misses nobody can read), and no later event turns a seed row into a draw.
        seed = _by_id(TestRealStore.seed_store())
        self.assertEqual([i for i, f in seed.items() if f["row"]["nondeterministic"]], ["LX68-CLK-R12"])
        real = S.Store(STORE, REPO).load()
        for _f, _l, e in self.after_seed(real):
            if e.get("ev") != "ROW":
                continue
            self.assertNotIn(e["id"], seed, "a later ROW event redefines the seed row %s" % e["id"])
            if e["nondeterministic"]:
                self.assertTrue(isinstance(e["note"], str) and e["note"].strip(), "%s is a draw row with no note naming the draw" % e["id"])

    def test_a2_haiku_rows_enter_model_read_with_every_grade_unreviewed(self):
        # C9-MAINT-14: the entry is a fact of the SEED PREFIX (the review pass replaces the `unreviewed` flags by hand grades appended AFTER the
        # seed, so the live fold no longer says "every grade unreviewed"); the appended grades are checked as GRADE events after the seed
        seed = TestRealStore.seed_store()
        haiku = [e for e in _events(seed, "ROW") if e["provenance"].get("head") == "haiku"]
        self.assertEqual(len(haiku), 40)
        self.assertEqual({e["provenance"]["class"] for e in haiku}, {"MODEL-READ"})
        haiku_ids = {e["id"] for e in haiku}
        grades = [g for g in _events(seed, "GRADE") if g["row"] in haiku_ids]
        self.assertEqual(len(grades), 60)  # round 3: 20, round 4: 40
        for g in grades:
            self.assertEqual((g["graded_by"], g["head"], g["unreviewed"]), ("MODEL", "haiku", True))
        self.assertEqual([e for e in grades if e["grade"] == "REFUTED"], [])
        real = S.Store(STORE, REPO).load()
        for _f, _l, e in self.after_seed(real):          # after the seed, anything naming a haiku row is a GRADE of it (a row is never redefined)
            if e.get("id") in haiku_ids or e.get("row") in haiku_ids:
                self.assertEqual(e["ev"], "GRADE", e)
        seeded = {(g["row"], g["against"]): g["grade"] for g in grades}
        now = {f["id"]: f["per_record"] for f in S.fold(real)}
        for (rid, against), g in seeded.items():         # and no haiku row has lost a record set it was graded against
            self.assertIn(against, now[rid], (rid, against))
            if g == "CONFIRMED":
                self.assertIn(now[rid][against], ("CONFIRMED", "REFUTED"), (rid, against))

    def test_a2_round_3_rows_lean_on_one_aggregate_and_r10_is_untested(self):
        # C9-MAINT-14: a fact of the SEED PREFIX (the review pass regrades R10 and may regrade the others by hand after the seed); on the
        # real store of any size the size-independent property is that a seed CONFIRMED never loosens
        seed = _by_id(TestRealStore.seed_store())
        for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11):
            f = seed["LX68-PIC-R%d" % i]
            self.assertEqual((f["grade"], f["strength"]), ("CONFIRMED", "INDIRECT"), i)
            self.assertEqual((f["record"]["path"], f["record"]["line"]), (PF + "A0-v-pic-only-serial.txt", 201), i)
            self.assertEqual(f["record"]["quote"], "BOX-CLASS: PIC-OUT kind=device exits=14")
        self.assertEqual(seed["LX68-PIC-R10"]["grade"], "UNTESTED")
        self.assertEqual(seed["LX68-PIC-R17"]["grade"], "UNTESTED")   # the report's CONTRADICTED, corrected in-run
        real = _by_id(S.Store(STORE, REPO).load())
        for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11):
            self.assertIn(real["LX68-PIC-R%d" % i]["grade"], ("CONFIRMED", "REFUTED"), i)

    def test_a2_the_six_mis_cut_round_4_rows_are_untested_with_the_plans_note(self):
        # C9-MAINT-14: the SEED PREFIX; the review pass appends a pointer grade to each of the six after the seed, and each old row stays
        seed = TestRealStore.seed_store()
        real = S.Store(STORE, REPO).load()
        real_ids = [e["id"] for e in _events(real, "ROW")]
        for i in (3, 4, 5, 12, 13, 17):
            self.assertEqual(real_ids.count("LX68-PCI-E%d" % i), 1, i)
            for _f, _l, e in self.after_seed(real):
                if e.get("id") == "LX68-PCI-E%d" % i or e.get("row") == "LX68-PCI-E%d" % i:
                    self.assertEqual(e["ev"], "GRADE", e)
            gs = [g for g in _events(seed, "GRADE") if g["row"] == "LX68-PCI-E%d" % i]
            self.assertEqual(len(gs), 2, i)
            h1 = [g for g in gs if g["against"] == "C9-P3h1"]
            self.assertEqual(len(h1), 1, i)
            self.assertEqual(h1[0]["grade"], "UNTESTED", i)
            self.assertIsNone(h1[0]["record"], i)
            self.assertTrue(h1[0]["note"].startswith(MISCUT), i)

    def test_a2_the_three_table_only_refuted_cells_are_untested_and_say_so(self):
        for i in (6, 10, 11):
            h1 = [g for g in _events(self.store, "GRADE") if g["row"] == "LX68-PCI-E%d" % i and g["against"] == "C9-P3h1"]
            self.assertEqual(h1[0]["grade"], "UNTESTED", i)
            self.assertIn("graded REFUTED in the report's extraction table only", h1[0]["note"], i)

    def test_a2_round_4_carries_two_grade_events_a_row_one_per_record(self):
        # C9-MAINT-14: two grade events a row, one per record set, on the SEED PREFIX; the grades a review appends after the seed name one of
        # those two record sets again (a regrade replaces its record set's grade in the fold) or a record set of their own
        seed = TestRealStore.seed_store()
        for i in range(1, 21):
            gs = [g for g in _events(seed, "GRADE") if g["row"] == "LX68-PCI-E%d" % i]
            self.assertEqual(sorted(g["against"] for g in gs), ["C9-P3h1", "C9-P3h2"], i)
        f = _by_id(seed)["LX68-PCI-E3"]
        self.assertEqual(f["per_record"], {"C9-P3h2": "CONFIRMED", "C9-P3h1": "UNTESTED"})
        self.assertEqual(f["grade"], "CONFIRMED")
        real = S.Store(STORE, REPO).load()
        pci = {"LX68-PCI-E%d" % i for i in range(1, 21)}
        for _f, _l, e in self.after_seed(real):
            if e.get("id") in pci or e.get("row") in pci:
                self.assertEqual(e["ev"], "GRADE", e)

    def test_a2_the_shorthands_resolve_to_the_real_lines(self):
        # opened by hand: P3h2 'Q2w:469' is raw-q2-serial.txt:469; 'Q1-find.txt :250' is raw-q1-serial.txt:250
        f = self.fold["LX68-USB-R17"]
        self.assertEqual((f["record"]["path"], f["record"]["line"]), (H2 + "raw-q2-serial.txt", 469))
        self.assertIn("USBSTS=0x0000000000000009", f["record"]["quote"])
        f = self.fold["LX68-PCI-E12"]
        self.assertEqual((f["record"]["path"], f["record"]["line"]), (H2 + "raw-q1-serial.txt", 250))
        f = self.fold["LX68-PCI-E8"]
        self.assertEqual((f["record"]["path"], f["record"]["line"]), (H1 + "raw-q1-serial.txt", 265))
        f = self.fold["LX68-PCI-E2"]
        self.assertEqual((f["record"]["path"], f["record"]["line"]), (H2 + "raw-q2-serial.txt", 781))
        f = self.fold["LX68-CLK-R3"]
        self.assertEqual((f["record"]["path"], f["record"]["line"]), (J0 + "raw-basefl-serial.txt", 423))

    def test_a1_the_record_cites_are_re_read_here_independently_of_the_tool(self):
        # the tool's own resolution is not trusted: five cites are re-read by this test's own code
        def line(path, n):
            with open(os.path.join(REPO, path), "rb") as fh:
                return fh.read().decode("utf-8", "replace").split("\n")[n - 1]
        self.assertIn("tsc: Fast TSC calibration failed", line(J0 + "raw-basefl-serial.txt", 119))
        self.assertIn("0.354000] tsc: Unable to calibrate against PIT", line(J0 + "raw-unitfl-serial.txt", 187))
        self.assertIn("BOX-CLASS: PIC-OUT kind=device exits=14", line(PF + "A0-v-pic-only-serial.txt", 201))
        self.assertIn("quirk_usb_early_handoff+0x0/0x190 took 17575 usecs", line(H2 + "raw-q2-serial.txt", 318))
        self.assertIn("addr=0x000000000000c00a dir=IN", line(H1 + "raw-q1-serial.txt", 265))

    def test_a2_every_confirmed_grade_names_a_record_with_a_quote_and_untested_names_none(self):
        for g in _events(self.store, "GRADE"):
            if g["grade"] == "CONFIRMED":
                self.assertTrue(g["record"]["quote"], g["row"])
                self.assertTrue(g["record"]["path"].startswith("planning/evidence/"), g["row"])
            else:
                self.assertIsNone(g["record"], g["row"])

    def test_a2_checks_are_written_only_in_the_closed_vocabulary_and_counted(self):
        # C9-MAINT-13: the seed's 20 counted checks on the SEED PREFIX; on the real store (any size) every checked row's kind is in the
        # closed vocabulary and every seed checked row is still checked (a row is immutable)
        real_checks = {e["id"]: e["check"]["kind"] for e in _events(S.Store(STORE, REPO).load(), "ROW") if e["check"]}
        self.assertTrue(all(k in S.CHECK_KINDS for k in real_checks.values()), real_checks)
        checks = [(e["id"], e["check"]["kind"]) for e in _events(TestRealStore.seed_store(), "ROW") if e["check"]]
        self.assertTrue({i for i, _k in checks} <= set(real_checks))
        self.assertEqual(len(checks), 20)   # 12 on the clock path, 8 on the hand-over, none on the haiku rows
        self.assertTrue(all(k in S.CHECK_KINDS for _i, k in checks))
        self.assertEqual(len([i for i, _k in checks if i.startswith("LX68-CLK")]), 12)
        self.assertEqual(len([i for i, _k in checks if i.startswith("LX68-USB")]), 8)
        self.assertEqual([i for i, _k in checks if i.startswith(("LX68-PIC", "LX68-PCI"))], [])

    def test_a2_the_pin_names_both_trees_and_every_row_cites_one_of_them(self):
        # C9-MAINT-13: the seed's four PINs and R12's source on the SEED PREFIX; on the real store (any size) every family has a PIN, in its
        # own file, that names both trees, and every row of the store cites one of the two trees its family's PIN names
        real = S.Store(STORE, REPO).load()
        pin_of = {(fn, e["family"]): e for fn, _l, e in real.events if e.get("ev") == "PIN"}
        for p in pin_of.values():
            for k in ("read_tree", "run_tree", "hole"):
                self.assertTrue(isinstance(p[k], str) and p[k], (p["family"], k))
        for fn, _l, e in real.events:
            if e.get("ev") == "ROW":
                p = pin_of.get((fn, e["family"]))
                self.assertIsNotNone(p, "%s has no PIN in %s" % (e["id"], fn))
                self.assertIn(e["source"]["tree"], (p["read_tree"], p["run_tree"]), e["id"])
        seed = TestRealStore.seed_store()
        pins = {e["family"]: e for e in _events(seed, "PIN")}
        self.assertEqual(sorted(pins), ["LX68-CLK", "LX68-PCI", "LX68-PIC", "LX68-USB"])
        self.assertTrue(set(pins) <= {f for _fn, f in pin_of})
        for p in pins.values():
            self.assertEqual((p["read_tree"], p["run_tree"]), ("linux-v6.8-upstream", "ubuntu-6.8.0-134-lab"))
            self.assertIn("backport", p["hole"])
        r12 = _by_id(seed)["LX68-CLK-R12"]["row"]["source"]
        self.assertEqual((r12["kind"], r12["tree"], r12["line"]), ("MEASURED", "ubuntu-6.8.0-134-lab", 190))

    def test_a2_the_cost_lines_carry_both_meters_and_the_unverified_mapping(self):
        # C9-MAINT-13: the seed's four cost lines on the SEED PREFIX; on the real store (any size) every cost line carries both meters as
        # non-negative integers and a stated mapping, and the seed's four are still there
        real_h = {e["id"]: e for e in _events(S.Store(STORE, REPO).load(), "HARVEST")}
        for k, e in real_h.items():
            for m in ("self_counted_tokens", "meter_total"):
                self.assertTrue(isinstance(e[m], int) and not isinstance(e[m], bool) and e[m] >= 0, (k, m))
            self.assertTrue(isinstance(e["meter_mapping"], str) and e["meter_mapping"], k)
        self.assertTrue({"H-CLK-S1", "H-PCI-H4", "H-PIC-H3", "H-USB-S2"} <= set(real_h))
        h = {e["id"]: e for e in _events(TestRealStore.seed_store(), "HARVEST")}
        self.assertEqual(sorted(h), ["H-CLK-S1", "H-PCI-H4", "H-PIC-H3", "H-USB-S2"])
        self.assertEqual([(h[k]["self_counted_tokens"], h[k]["meter_total"]) for k in ("H-CLK-S1", "H-USB-S2", "H-PIC-H3", "H-PCI-H4")],
                         [(50000, 157989), (25000, 120276), (8000, 122395), (8000, 101869)])
        self.assertEqual([h[k]["head"] for k in ("H-CLK-S1", "H-USB-S2", "H-PIC-H3", "H-PCI-H4")], ["sonnet-5-5", "sonnet-5-5", "haiku", "haiku"])
        self.assertEqual([h[k]["effort"] for k in ("H-PIC-H3", "H-PCI-H4")], ["medium", "medium"])
        for k in h:
            self.assertTrue(h[k]["meter_mapping"].startswith("UNVERIFIED MAPPING"), k)
        self.assertEqual((h["H-CLK-S1"]["rows"], h["H-CLK-S1"]["rows_stored"]), (18, 19))
        # the head sums do not depend on the unverified mapping: sonnet 157989 + 120276, haiku 122395 + 101869
        self.assertEqual(157989 + 120276, 278265)
        self.assertEqual(122395 + 101869, 224264)

    def test_a1_cost_view_and_check_run_and_write_nothing(self):
        # C9-MAINT-13: the real store at any size (a file count of four or more, totals of at least the seed's); the files are hashed as
        # files (a folder inside the store is not one); the cost totals of the seed are read from the tool run over the SEED PREFIX
        before, names = _tree_sha(STORE), sorted(os.listdir(STORE))
        r = _run_store("--check", store_dir=STORE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        import re
        m = re.search(r"CHECK GREEN: (\d+) file\(s\), (\d+) event\(s\), (\d+) row\(s\), (\d+) grade\(s\); every rule holds", r.stdout)
        self.assertIsNotNone(m, r.stdout)
        self.assertTrue(int(m.group(1)) >= 4 and int(m.group(2)) >= 186 and int(m.group(3)) >= 79 and int(m.group(4)) >= 99, m.group(0))
        v = _run_store("--view", store_dir=STORE)
        self.assertEqual(v.returncode, 0)
        vl = v.stdout.splitlines()
        self.assertGreaterEqual(len(vl), 79)
        self.assertTrue(vl[0].startswith("LX68-CLK-R1 "), vl[0])
        self.assertIn("CONFIRMED", vl[0])
        self.assertIn("raw-basefl-serial.txt:119", vl[0])
        c = _run_store("--cost", store_dir=STORE)
        self.assertEqual(c.returncode, 0)
        for token in ("H-CLK-S1", "157989", "120276", "122395", "101869", "UNVERIFIED"):
            self.assertIn(token, c.stdout, token)
        d = tempfile.mkdtemp(prefix="ip1-seed-")
        try:
            TestRealStore.seed_prefix(d)
            cs = _run_store("--cost", store_dir=d)                      # the head sums are the SEED's: asserted over the seed prefix
            self.assertEqual(cs.returncode, 0)
            for token in ("278265", "224264"):
                self.assertIn(token, cs.stdout, token)
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(_tree_sha(STORE), before)
        self.assertEqual(sorted(os.listdir(STORE)), names)

    def test_a1_the_only_writes_in_store_py_are_the_append_path(self):
        tree = ast.parse(_read(STORE_PY, "r"))
        modes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open":
                mode = None
                if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    mode = node.args[1].value
                for kw in node.keywords:
                    if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                        mode = kw.value.value
                if mode and any(c in mode for c in "wax+"):
                    modes.append(mode)
        self.assertEqual(modes, ["ab", "ab"])   # both in append_event: the scratch copy and the one appended line


# ======================================================================================================================
# A3 — the validator can fail: each plant on a scratch copy, red with the rule named; the green control beside them
# ======================================================================================================================
class TestPlants(_Scratch):
    CLK = "linux-6.8-clock.jsonl"
    PCI = "linux-6.8-pci-direct.jsonl"
    USB = "linux-6.8-usb-handover.jsonl"

    def test_control_the_unmodified_copy_is_green(self):
        self.assertEqual([str(p) for p in self.check()], [])

    def test_plant_a_row_missing_its_source(self):
        def drop(ev):
            ev = dict(ev)
            del ev["source"]
            return ev
        n = self.mutate(self.CLK, lambda e: e.get("id") == "LX68-CLK-R7", drop)
        p = self.check()
        self.assertTrue(_red(p, "ROW-SHAPE", "missing field(s) source"), [str(x) for x in p])
        self.assertTrue(any(x.where == "%s:%d" % (self.CLK, n) for x in p))

    def test_plant_a_row_missing_any_other_field(self):
        for field in ("path", "act", "condition", "prediction", "check", "provenance", "nondeterministic", "note", "family"):
            with self.subTest(field=field):
                self.reset()
                self.mutate(self.USB, lambda e: e.get("id") == "LX68-USB-R5", lambda e, f=field: {k: v for k, v in e.items() if k != f})
                self.assertTrue(_red(self.check(), "ROW-SHAPE", "missing field(s) " + field), field)

    def test_plant_a_grade_outside_the_three(self):
        for bad in ("PARTIAL", "TESTABLE", "CONTRADICTED", "confirmed"):
            with self.subTest(grade=bad):
                self.reset()
                self.mutate(self.CLK, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R16", lambda e, b=bad: dict(e, grade=b))
                self.assertTrue(_red(self.check(), "GRADE-VOCAB", bad))

    def test_plant_a_confirmed_with_an_unresolved_record(self):
        pred = lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R8" and e["grade"] == "CONFIRMED"
        # (1) the line is past the end of the file
        self.mutate(self.CLK, pred, lambda e: dict(e, record=dict(e["record"], line=99999)))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "past the end"))
        # (2) the line exists but does not contain the quote
        self.reset()
        self.mutate(self.CLK, pred, lambda e: dict(e, record=dict(e["record"], line=1)))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "does not contain the quote"))
        # (3) the path does not exist
        self.reset()
        self.mutate(self.CLK, pred, lambda e: dict(e, record=dict(e["record"], path="planning/evidence/NO-SUCH/raw-none-serial.txt")))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "does not exist"))
        # (4) the cite carries no quote: a bare line number is vacuous
        self.reset()
        self.mutate(self.CLK, pred, lambda e: dict(e, record=dict(e["record"], quote="")))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "no quote"))
        # (5) a path that climbs out of the repository
        self.reset()
        self.mutate(self.CLK, pred, lambda e: dict(e, record=dict(e["record"], path="../../../etc/hostname")))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "not a relative path inside the repo"))
        # (6) an extra cite in `also` that does not resolve
        self.reset()
        self.mutate(self.CLK, pred, lambda e: dict(e, also=[dict(e["record"], line=99999)]))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "also[0]"))

    def test_plant_an_unresolved_shorthand_is_not_a_record(self):
        self.mutate(self.PCI, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-PCI-E1" and e["against"] == "C9-P3h2",
                    lambda e: dict(e, record=dict(path="Q1-find.txt", line=250, quote="Using configuration type 1")))
        self.assertTrue(_red(self.check(), "RECORD-RESOLVES", "does not exist"))

    def test_plant_a_duplicate_id(self):
        i, ev = self.find(self.CLK, lambda e: e.get("id") == "LX68-CLK-R9")
        ls = self.lines(self.CLK)
        ls.insert(i + 1, ls[i])
        self.write(self.CLK, ls)
        p = self.check()
        self.assertTrue(_red(p, "DUPLICATE-ID", "LX68-CLK-R9"), [str(x) for x in p])

    def test_plant_a_confirmed_later_loosened_to_untested(self):
        i, g = self.find(self.USB, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-USB-R17")
        loosened = dict(g, grade="UNTESTED", record=None, also=[], strength=None, note="a later hand loosens it")
        ls = self.lines(self.USB)
        last_grade = max(k for k, l in enumerate(ls) if json.loads(l)["ev"] == "GRADE")
        ls.insert(last_grade + 1, json.dumps(loosened))
        self.write(self.USB, ls)
        p = self.check()
        self.assertTrue(_red(p, "NEVER-LOOSENS", "CONFIRMED to UNTESTED is refused"), [str(x) for x in p])
        # the control beside it: the same row regraded CONFIRMED again (a second record, same grade) is lawful
        self.reset()
        ls = self.lines(self.USB)
        ls.insert(last_grade + 1, json.dumps(dict(g, note="regraded, same grade")))
        self.write(self.USB, ls)
        self.assertEqual([str(x) for x in self.check()], [])

    def test_plant_refuted_is_final(self):
        # a planted REFUTED by a hand with a resolved record, then a later CONFIRMED against the same record set
        i, g = self.find(self.USB, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-USB-R14")
        refuted = dict(g, row="LX68-USB-R9", grade="REFUTED", graded_by="HAND", head=None, unreviewed=False, strength=None, note="planted")
        confirmed_after = dict(refuted, grade="CONFIRMED", note="planted: tries to un-refute")
        ls = self.lines(self.USB)
        last_grade = max(k for k, l in enumerate(ls) if json.loads(l)["ev"] == "GRADE")
        ls[last_grade + 1:last_grade + 1] = [json.dumps(refuted)]
        self.write(self.USB, ls)
        self.assertEqual([str(x) for x in self.check()], [], "a REFUTED with a resolved record by a hand is lawful on its own")
        ls = self.lines(self.USB)
        ls.insert(last_grade + 2, json.dumps(confirmed_after))
        self.write(self.USB, ls)
        self.assertTrue(_red(self.check(), "NEVER-LOOSENS", "REFUTED and final"))

    def test_plant_a_model_refuted_is_not_a_store_grade(self):
        i, g = self.find(self.PCI, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-PCI-E1" and e["against"] == "C9-P3h2")
        self.mutate(self.PCI, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-PCI-E3" and e["against"] == "C9-P3h1",
                    lambda e: dict(e, grade="REFUTED", record=g["record"], also=[]))
        self.assertTrue(_red(self.check(), "REFUTED-REVIEWED", "unreviewed model grade"))

    def test_plant_a_models_own_grade_marked_reviewed(self):
        self.mutate(self.CLK, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R1", lambda e: dict(e, unreviewed=False))
        self.assertTrue(_red(self.check(), "GRADE-UNREVIEWED"))

    def test_plant_a_check_of_an_unknown_kind(self):
        self.mutate(self.CLK, lambda e: e.get("id") == "LX68-CLK-R8", lambda e: dict(e, check={"kind": "regex_anywhere", "regex": "x"}))
        p = self.check()
        self.assertTrue(_red(p, "CHECK-KIND", "regex_anywhere"), [str(x) for x in p])
        self.reset()
        self.mutate(self.CLK, lambda e: e.get("id") == "LX68-CLK-R14", lambda e: dict(e, check=dict(e["check"], when={"flavour": 1})))
        self.assertTrue(_red(self.check(), "CHECK-KIND", "when-guard"))

    def test_plant_a_row_before_its_pin(self):
        i, pin = self.find(self.CLK, lambda e: e.get("ev") == "PIN")
        ls = self.lines(self.CLK)
        row_at = next(k for k, l in enumerate(ls) if json.loads(l)["ev"] == "ROW")
        ls[i], ls[row_at] = ls[row_at], ls[i]      # the PIN and the first ROW swap places
        self.write(self.CLK, ls)
        p = self.check()
        self.assertTrue(_red(p, "PIN-FIRST", "LX68-CLK-R1"), [str(x) for x in p])

    def test_plant_a_grade_naming_a_row_that_does_not_exist(self):
        self.mutate(self.CLK, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R16", lambda e: dict(e, row="LX68-CLK-R99"))
        self.assertTrue(_red(self.check(), "GRADE-ROW", "LX68-CLK-R99"))

    def test_plant_a_grade_placed_before_its_row(self):
        ls = self.lines(self.USB)
        k = next(k for k, l in enumerate(ls) if json.loads(l)["ev"] == "GRADE")
        g = ls.pop(k)
        ls.insert(1, g)                                  # right after the PIN, before any ROW
        self.write(self.USB, ls)
        self.assertTrue(_red(self.check(), "GRADE-ROW"))

    def test_plant_an_unknown_event_kind_and_a_bad_line(self):
        ls = self.lines(self.CLK)
        ls.append(json.dumps({"ev": "STATUS", "row": "LX68-CLK-R1", "status": "CLOSED"}))
        self.write(self.CLK, ls)
        self.assertTrue(_red(self.check(), "KIND", "STATUS"))
        self.reset()
        ls = self.lines(self.CLK)
        ls.append("{not json")
        self.write(self.CLK, ls)
        self.assertTrue(_red(self.check(), "PARSE", "not JSON"))
        self.reset()
        with open(os.path.join(self.copy, self.CLK), "a", encoding="utf-8") as fh:
            fh.write("\n")   # a blank line
        self.assertTrue(_red(self.check(), "PARSE", "blank line"))

    def test_plant_a_harvest_whose_row_count_is_not_the_rows_citing_it(self):
        self.mutate(self.CLK, lambda e: e.get("ev") == "HARVEST", lambda e: dict(e, rows_stored=18))
        self.assertTrue(_red(self.check(), "HARVEST", "19 ROW events"))
        self.reset()
        self.mutate(self.CLK, lambda e: e.get("ev") == "HARVEST", lambda e: None)
        self.assertTrue(_red(self.check(), "HARVEST", "no HARVEST line defines"))

    def test_plant_strength_on_a_non_confirmed_grade(self):
        self.mutate(self.CLK, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R16", lambda e: dict(e, strength="WEAK"))
        self.assertTrue(_red(self.check(), "GRADE-SHAPE", "CONFIRMED grade only"))


class TestAppendOnlyAgainstGit(_Scratch):
    """The append-only plants run in a scratch git repository: the store copy is committed, then edited."""
    CLK = "linux-6.8-clock.jsonl"

    def _git(self, *args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        r = subprocess.run(["git", "-C", self.tmp] + list(args), capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)

    def _commit_copy(self):
        self._git("init", "-q")
        self._git("add", "contracts")
        self._git("commit", "-q", "--no-verify", "-m", "scratch base")

    def test_control_committed_then_untouched_is_green(self):
        self._commit_copy()
        self.assertEqual([str(p) for p in self.check(git=True)], [])

    def test_control_a_lawful_append_after_commit_is_green(self):
        self._commit_copy()
        with open(os.path.join(self.copy, self.CLK), "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ev": "HARVEST", "id": "H-PLANT", "families": ["LX68-CLK"], "head": "sonnet-5-5", "effort": None,
                                 "day": "2026-10-10", "rows": 0, "rows_stored": 0, "self_counted_tokens": 1, "meter_total": 1,
                                 "meter_mapping": "UNVERIFIED MAPPING", "grades": {}, "note": "a lawful appended line"}) + "\n")
        self.assertEqual([str(p) for p in self.check(git=True)], [])

    def test_plant_a_line_inserted_in_the_middle_is_not_an_append(self):
        self._commit_copy()
        i, g = self.find(self.CLK, lambda e: e.get("ev") == "GRADE" and e["row"] == "LX68-CLK-R8")
        ls = self.lines(self.CLK)
        ls.insert(i + 1, json.dumps(dict(g, note="regraded later")))
        self.write(self.CLK, ls)
        self.assertTrue(_red(self.check(git=True), "APPEND-ONLY"))

    def test_plant_a_middle_line_edited_after_commit(self):
        self._commit_copy()
        n = self.mutate(self.CLK, lambda e: e.get("id") == "LX68-CLK-R9", lambda e: dict(e, note="edited after the commit"))
        self.assertEqual([str(p) for p in self.check(git=False)], [], "the edit is a valid line: only the git rule can see it")
        p = self.check(git=True)
        self.assertTrue(_red(p, "APPEND-ONLY", "not a prefix"), [str(x) for x in p])
        self.assertTrue(any(x.rule == "APPEND-ONLY" and x.where == "%s:%d" % (self.CLK, n) for x in p), [str(x) for x in p])

    def test_plant_a_committed_line_removed(self):
        self._commit_copy()
        ls = self.lines(self.CLK)
        self.write(self.CLK, ls[:-1])
        self.assertTrue(_red(self.check(git=True), "APPEND-ONLY"))

    def test_plant_the_file_rewritten_whole(self):
        self._commit_copy()
        ls = self.lines(self.CLK)
        self.write(self.CLK, list(reversed(ls)))
        self.assertTrue(_red(self.check(git=True), "APPEND-ONLY"))

    def test_an_untracked_store_is_not_compared_and_says_nothing(self):
        # no repository holds the scratch copy: there is no committed copy to be a prefix of
        self.assertEqual([str(p) for p in self.check(git=True)], [])


class TestAppendCommand(_Scratch):
    """--append: the one writer. It writes one line, and only after the whole store with that line passes every rule."""

    def _event(self):
        return {"ev": "GRADE", "row": "LX68-CLK-R16", "against": "C9-P3j0", "grade": "CONFIRMED",
                "record": {"path": J0 + "raw-basefl-serial.txt", "line": 119, "quote": "tsc: Fast TSC calibration failed"},
                "also": [], "day": "2026-10-10", "graded_by": "HAND", "head": None, "unreviewed": False,
                "strength": "INDIRECT", "note": "a hand tightens an untested row"}

    def test_a_valid_event_is_appended_as_exactly_one_line(self):
        target = os.path.join(self.copy, "linux-6.8-clock.jsonl")
        before = _read(target)
        r = _run_store("--append", target, json.dumps(self._event()), "--no-git", store_dir=self.copy)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        after = _read(target)
        self.assertTrue(after.startswith(before))
        self.assertEqual(after[len(before):].count(b"\n"), 1)
        self.assertEqual([str(p) for p in self.check()], [])
        self.assertEqual(_by_id(S.Store(self.copy, REPO).load())["LX68-CLK-R16"]["grade"], "CONFIRMED")

    def test_an_invalid_event_is_refused_and_nothing_is_written(self):
        target = os.path.join(self.copy, "linux-6.8-clock.jsonl")
        before = _tree_sha(self.copy)
        bad = dict(self._event(), grade="PARTIAL")
        r = _run_store("--append", target, json.dumps(bad), "--no-git", store_dir=self.copy)
        self.assertEqual(r.returncode, 1)
        self.assertIn("GRADE-VOCAB", r.stdout)
        self.assertIn("NOT APPENDED", r.stdout)
        self.assertEqual(_tree_sha(self.copy), before)
        loosening = dict(self._event(), row="LX68-CLK-R1", grade="UNTESTED", record=None, strength=None)
        r = _run_store("--append", target, json.dumps(loosening), "--no-git", store_dir=self.copy)
        self.assertEqual(r.returncode, 1)
        self.assertIn("NEVER-LOOSENS", r.stdout)
        self.assertEqual(_tree_sha(self.copy), before)

    def test_a_file_that_is_not_json_is_refused(self):
        target = os.path.join(self.copy, "linux-6.8-clock.jsonl")
        before = _tree_sha(self.copy)
        r = _run_store("--append", target, "{broken", "--no-git", store_dir=self.copy)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(_tree_sha(self.copy), before)


# ======================================================================================================================
# A4 — the NO SWEEP reaches the rows
# ======================================================================================================================
class TestNoSweepReachesTheRows(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run([sys.executable, NOSWEEP] + list(args), capture_output=True, text=True, cwd=REPO)

    def test_a4_contract_mode_finds_the_row_citing_tsc_c_1569(self):
        r = self._run("contract:tsc.c:1569")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("LX68-CLK-R1 ", r.stdout)
        row = [l for l in r.stdout.splitlines() if l.lstrip().startswith("LX68-CLK-R1 ")][0]
        self.assertIn("arch/x86/kernel/tsc.c:1569, 1506-1515", row)
        self.assertIn("CONFIRMED", row)

    def test_a4_contract_mode_finds_nothing_for_a_fact_no_row_carries(self):
        r = self._run("contract:zzzz-no-such")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("TOTAL 0 row(s)", r.stdout)
        self.assertNotIn("LX68-", r.stdout)

    def test_a4_contract_mode_reads_the_prediction_text_too(self):
        r = self._run("contract:first PIT exit is a port-0x61 READ")
        self.assertIn("LX68-CLK-R3 ", r.stdout)

    def test_a4_the_selftest_has_nine_controls_and_passes(self):
        r = self._run("--selftest")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for n in range(1, 8):
            self.assertIn("CONTROL %d " % n, r.stdout)
        self.assertIn("CONTROL 8 (contract:tsc.c:1569)", r.stdout)
        self.assertIn("CONTROL 9 (contract:zzzz-no-such)", r.stdout)
        self.assertIn("SELFTEST PASS", r.stdout)


class TestNoSweepControlCanFail(unittest.TestCase):
    """Control 8 must be able to fail: a scratch root whose store lacks the row LX68-CLK-R1 reds the selftest."""

    def test_a4_control_8_fails_on_a_store_without_the_row_and_the_existing_controls_still_pass(self):
        tmp = tempfile.mkdtemp(prefix="ip1-nosweep-")
        try:
            os.makedirs(os.path.join(tmp, "planning", "build"))
            os.makedirs(os.path.join(tmp, "planning", "exec"))
            os.makedirs(os.path.join(tmp, "tools", "contract"))
            os.symlink(os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log"), os.path.join(tmp, "planning", "build", "BOARD-EVENTS.log"))
            for n in os.listdir(os.path.join(REPO, "planning", "exec")):
                if n.startswith("C9-") and n.endswith(".md"):
                    os.symlink(os.path.join(REPO, "planning", "exec", n), os.path.join(tmp, "planning", "exec", n))
            os.symlink(STORE_PY, os.path.join(tmp, "tools", "contract", "store.py"))
            shutil.copytree(STORE, os.path.join(tmp, "planning", "contracts"))
            clock = os.path.join(tmp, "planning", "contracts", "linux-6.8-clock.jsonl")
            kept = [l for l in _read(clock, "r").split("\n")[:-1] if json.loads(l).get("id") != "LX68-CLK-R1"]
            with open(clock, "w", encoding="utf-8") as fh:
                fh.write("\n".join(kept) + "\n")
            r = subprocess.run([sys.executable, NOSWEEP, "--root", tmp, "--selftest"], capture_output=True, text=True, cwd=REPO)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("FAIL: LX68-CLK-R1 not found", r.stdout)
            self.assertIn("CONTROL 9 (contract:zzzz-no-such): 0 row(s) ok", r.stdout)
            self.assertIn("SELFTEST FAIL", r.stdout)
            for line in r.stdout.splitlines():
                if line.startswith(("CONTROL 3", "CONTROL 7")):
                    self.assertIn("ok", line)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestReadme(unittest.TestCase):
    def test_the_readme_carries_the_standard_header_and_is_not_a_live_doc(self):
        head = _read(os.path.join(STORE, "README.md"), "r").split("\n")[:12]
        text = "\n".join(head)
        self.assertIn("gov-" "os provenance", text)
        self.assertIn("<!-- doc: class=EVIDENCE status=see-the-board-fold verified=2026-10-10 -->", text)


if __name__ == "__main__":
    unittest.main()
