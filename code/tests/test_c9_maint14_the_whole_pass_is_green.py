# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (an append-only file of graded expectation rows about the Linux a freestanding body hosts; the review pass of a cheaper
# model's rows is built here as lawful appended lines on a scratch copy of the folder, and the regression tests that pin the seed are
# run against every step of it). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-14 — THE WHOLE REVIEW PASS LEAVES EVERY STORE PIN GREEN
(planning/exec/C9-MAINT-14-THE-GROWTH-TESTS-COUNT-FROM-THE-STORE-AS-FOUND-AND-THE-CHEAP-ROW-PINS-FOLLOW-THE-SEED.md, sha256
9f9e59dc2113549c0596a78670253e30bd4861c1ee48670b9d01729e77556cbc; archi :6897, mtr :6898).

HOST ONLY. No boot, no src, no qemu. RE-MINT 1 (plan bf62c21a4c47115c526c2aee3328b084b5d9ed16eab2df73533131b50b32e319; archi :6907, mtr :6910):
every store this module builds is a scratch folder holding the SEED PREFIX of the store (C9-IP1's `seed_prefix`: each seed file cut at the
seed's own line count) and a fixture README, and NOTHING ELSE of the real store: no file, row, grade, harvest id or total. The real store grows
beneath it (a fifth file already; the harvest's batches and the real review pass will add rows and ids of their own), so a scratch copied from
the real files can meet an id its own pass builds, which is DUPLICATE-ID. planning/contracts is hashed at import and after the module's last
test and is never written. Every count asserted is the scratch as found (read by `store.py --check` before the pass) plus what the pass's own
event lists add.
RE-MINT 2 (plan 74ea33bdb2015e4ec8cb4230d565e3bcb64bc9a691f9c25a2eead88bedb135e0; archi :6917, mtr :6919): a TENTH test, the draw-row pin of C9-IP1, is
named and run beside the four; the pass's new family carries a draw row (nondeterministic true, a note naming the draw); the A3 matrix has its cells.

THE PASS (C9-IP4 plan section 1 F4 and its A2, built here from the plan, in four steps, each landed by ONE `store.py --append-batch`):
  1 batch      two NEW family files, each a PIN, rows (one with a check, one graded CONFIRMED against a resolving record), their grades and
               a HARVEST line, in ONE batch spanning two files
  2 regrades   a HAND grade (head null, unreviewed false) for EVERY grade event the cheaper head holds on its rows, against the same
               record set, strength INDIRECT kept on round 3's aggregate rows; the one round-3 row the model left UNTESTED (PIC-R10) is
               regraded CONFIRMED / INDIRECT on the same aggregate line, the eleventh of the eleven
  3 re-cuts    six NEW rows for the six round-4 rows the run cut wrong, each a hand re-cut citing the old row, and a pointer on each old
               row (its grade stays UNTESTED, its note names the successor)
  4 successors four NEW rows carrying a `when`-guarded check for the unguarded absences (CLK-R18, USB-R13, USB-R15) and for the one that
               names a line only a scratch build printed (USB-R17), each old row kept with a pointer to its successor
Every id the pass mints ends -M14 or names a -M14 family, so a later real harvest cannot collide with it.

  A2  after each step `store.py --check` is GREEN, the counts are the store as found plus the step's own lines, and the named tests (the
      eleven C9-MAINT-13 re-pointed, the four C9-IP1 cheap-row pins) run through unittest's own runner against the grown copy are green,
      step by step and together.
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
sys.path.insert(0, HERE)
from contract import store as S  # noqa: E402
import test_c9_ip1_the_contract_store as _ip1  # noqa: E402  (its seed_prefix and SEED_FILES: the one definition of the seed)

STORE = os.path.join(REPO, "planning/contracts")
STORE_PY = os.path.join(REPO, "tools", "contract", "store.py")
IP1, IP2, IP5 = "test_c9_ip1_the_contract_store", "test_c9_ip2_the_contract_join", "test_c9_ip5_the_player"
DAY = "2026-10-10"
FOUR = (  # the four C9-IP1 tests that pinned the live fold of the cheaper head's rows
    (IP1, "TestRealStore", "test_a2_haiku_rows_enter_model_read_with_every_grade_unreviewed"),
    (IP1, "TestRealStore", "test_a2_round_3_rows_lean_on_one_aggregate_and_r10_is_untested"),
    (IP1, "TestRealStore", "test_a2_the_six_mis_cut_round_4_rows_are_untested_with_the_plans_note"),
    (IP1, "TestRealStore", "test_a2_round_4_carries_two_grade_events_a_row_one_per_record"),
)
TENTH = (  # RE-MINT 2 (F4): the draw-row pin, found by the real batches' rehearsal
    (IP1, "TestRealStore", "test_a2_the_lpj_row_is_marked_a_draw_and_it_is_the_only_one"),
)
FIVE = FOUR + TENTH
MISCUT_IDS = (3, 4, 5, 12, 13, 17)
SUCCESSORS = (  # (old row id, successor id, guard line the boot prints only once the path is reached)
    ("LX68-CLK-R18", "LX68-CLK-R18-M14", "tsc: Fast TSC calibration failed"),
    ("LX68-USB-R13", "LX68-USB-R13-M14", "SPK-H2-REGS: when=before-guest USBCMD="),
    ("LX68-USB-R15", "LX68-USB-R15-M14", "SPK-H2-REGS: when=before-guest USBCMD="),
    ("LX68-USB-R17", "LX68-USB-R17-M14", "SPK-H2-REGS: when=after-guest USBCMD="),
)
PF_LINE = "BOX-CLASS: PIC-OUT kind=device exits=14"
STEPS = ("batch", "regrades", "recuts", "successors")


def _files_sha(d):
    out = {}
    for f in sorted(os.listdir(d)):
        if os.path.isfile(os.path.join(d, f)):
            with open(os.path.join(d, f), "rb") as fh:
                out[f] = hashlib.sha256(fh.read()).hexdigest()
    return out


REAL_BEFORE = _files_sha(STORE)


README_FIXTURE = "a fixture README: the scratch store folder of C9-MAINT-14 (the real README is not copied)\n"


def scratch_copy():
    """A scratch store folder under a folder named planning/contracts: the SEED PREFIX of the store (IP1's `seed_prefix`, each seed file cut at
    the seed's own line count, read from whatever `STORE` the IP1 module points at) and a fixture README. Nothing else of the real store is
    copied, so the real store's growth (a new file, a row, a grade, a harvest id) cannot reach it. Returns (tmp, store_dir)."""
    tmp = tempfile.mkdtemp(prefix="m14-")
    d = os.path.join(tmp, "planning", "contracts")
    _ip1.TestRealStore.seed_prefix(d)
    with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(README_FIXTURE)
    return tmp, d


def copy_the_real_store(src):
    """THE PLANT, not used by the pass: the way this module used to build its scratch, every file of `src` copied. Kept so the leak check
    below can be shown to FAIL on it."""
    tmp = tempfile.mkdtemp(prefix="m14-plant-")
    d = os.path.join(tmp, "planning", "contracts")
    os.makedirs(d)
    for f in os.listdir(src):
        if os.path.isfile(os.path.join(src, f)):
            shutil.copy2(os.path.join(src, f), os.path.join(d, f))
    return tmp, d


def scratch_leaks(d):
    """What of the real store a scratch folder carries beyond the seed: a store file that is not one of the four seed files, a seed file whose
    bytes are not the seed's (the sha256 constants of IP1's SEED_FILES, no store read), a README that is not the fixture. Empty = a clean scratch."""
    seed = _ip1.TestRealStore.SEED_FILES
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".jsonl") and f not in seed:
            out.append("%s: a store file that is not a seed file" % f)
    for fn, (_n, sha) in sorted(seed.items()):
        path = os.path.join(d, fn)
        if not os.path.isfile(path):
            out.append("%s: the seed file is missing" % fn)
            continue
        with open(path, "rb") as fh:
            if hashlib.sha256(fh.read()).hexdigest() != sha:
                out.append("%s: not the seed's bytes (rows, grades or lines past the seed)" % fn)
    readme = os.path.join(d, "README.md")
    text = None
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as fh:
            text = fh.read()
    if text != README_FIXTURE:
        out.append("README.md: not the fixture")
    return out


# ======================================================================================================================
# the pass, built from the scratch store as found (a store folder in, four lists of {"file", "event"} out)
def _events(d):
    return S.Store(d, REPO).load().events


def _latest_grades(d, ids):
    """{(row, against): (file, event)} the newest GRADE event of each record set of each row in `ids`."""
    out = {}
    for fn, _ln, ev in _events(d):
        if ev.get("ev") == "GRADE" and ev["row"] in ids:
            out[(ev["row"], ev["against"])] = (fn, ev)
    return out


def _new_family(tag, nrows):
    """One new family file: a PIN, nrows rows (the first with a `line_present` check, graded CONFIRMED against the PIC-OUT aggregate line of
    the held serial; the rest unchecked and UNTESTED), their grades and the HARVEST line that defines them, the file's own name returned."""
    fam = "LX68-M14%s" % tag
    fn = "linux-6.8.12-m14-%s.jsonl" % tag.lower()
    hid = "H-M14-%s" % tag
    ev = [{"ev": "PIN", "family": fam, "day": DAY, "read_tree": "linux-v6.8.12-upstream", "read_detail": "a fixture family read from the lab's own v6.8.12 tree",
           "run_tree": "ubuntu-6.8.0-134-lab", "run_detail": "the lab guest's own vmlinuz", "hole": "a fixture family: the backport hole is the one the seed names"}]
    for n in range(1, nrows + 1):
        chk = {"kind": "line_present", "regex": "PIC-OUT kind=device"} if n == 1 else None
        ev.append({"ev": "ROW", "id": "%s-R%d" % (fam, n), "family": fam,
                   "source": {"kind": "KERNEL", "tree": "linux-v6.8.12-upstream", "file": "drivers/usb/host/pci-quirks.c", "lines": "%d-%d" % (n * 10, n * 10 + 5)},
                   "path": "a fixture path %d" % n, "act": "a fixture act %d" % n, "condition": "a fixture condition", "prediction": "a fixture prediction",
                   "check": chk, "provenance": {"class": "MODEL-READ", "head": "sonnet-5-5", "harvest": hid},
                   "nondeterministic": n == nrows,        # the last row is a DRAW row: a stated reason in its note (RE-MINT 2, F4)
                   "note": "a draw: the allocator address this fixture row reads (a fixture of the plan's growth)" if n == nrows else ""})
    pf = "planning/evidence/C9-P3f-THE-BOX-DELIVERS-A-TIMER-TICK/A0-v-pic-only-serial.txt"
    for n in range(1, nrows + 1):
        conf = n == 1
        ev.append({"ev": "GRADE", "row": "%s-R%d" % (fam, n), "against": "C9-P3f", "grade": "CONFIRMED" if conf else "UNTESTED",
                   "record": {"path": pf, "line": 201, "quote": PF_LINE} if conf else None, "also": [], "day": DAY, "graded_by": "MODEL",
                   "head": "sonnet-5-5", "unreviewed": True, "strength": "INDIRECT" if conf else None, "note": "a fixture grade"})
    ev.append({"ev": "HARVEST", "id": hid, "families": [fam], "head": "sonnet-5-5", "effort": None, "day": DAY, "rows": nrows, "rows_stored": nrows,
               "self_counted_tokens": 4000, "meter_total": 9000, "meter_mapping": "a fixture harvest of the plan's own growth",
               "grades": {"CONFIRMED": 1, "REFUTED": 0, "UNTESTED": nrows - 1}, "note": "fixture"})
    return [{"file": fn, "event": e} for e in ev]


def build_pass(d):
    """The four steps of the pass built from the store at `d`: [(label, [{"file", "event"}...])]. Nothing is written."""
    evs = _events(d)
    rows = {e["id"]: (fn, e) for fn, _l, e in evs if e.get("ev") == "ROW"}
    hk = {i for i, (_f, e) in rows.items() if e["provenance"].get("head") == "haiku"}
    # step 1 — the batch
    s1 = _new_family("ROAD", 4) + _new_family("TIMER", 3)
    # step 2 — a HAND grade of every grade the cheaper head holds, the same record set, the strength kept
    s2 = []
    for (rid, _against), (fn, g) in sorted(_latest_grades(d, hk).items(), key=lambda kv: (kv[1][0], kv[0])):
        h = dict(g)
        h.update(graded_by="HAND", head=None, unreviewed=False, day=DAY)
        h["note"] = "reviewed by hand against the record (C9-IP4 F4). " + g["note"]
        s2.append({"file": fn, "event": h})
    r1 = _latest_grades(d, {"LX68-PIC-R1"})[("LX68-PIC-R1", "C9-P3f")][1]
    for i, ge in enumerate(s2):
        e = ge["event"]
        if e["row"] == "LX68-PIC-R10" and e["grade"] == "UNTESTED":    # the eleventh aggregate row: UNTESTED -> CONFIRMED / INDIRECT
            e.update(grade="CONFIRMED", record=dict(r1["record"]), also=[], strength="INDIRECT",
                     note="reviewed by hand against the record (C9-IP4 F4): the same aggregate line as R1 to R9 and R11, one repeat counted (exits=14 is 15 accesses)")
    # step 3 — six re-cut rows and a pointer on each old row
    s3 = []
    for n in MISCUT_IDS:
        old = "LX68-PCI-E%d" % n
        fn, o = rows[old]
        new = dict(o)
        new.update(id=old + "-M14", provenance={"class": "HAND"}, check=None,
                   note="a hand re-cut of %s against the source's sanity gate (C9-IP4 F4); the old row stays UNTESTED" % old)
        s3.append({"file": fn, "event": new})
    for n in MISCUT_IDS:
        old = "LX68-PCI-E%d" % n
        fn, g = _latest_grades(d, {old})[(old, "C9-P3h1")]
        p = dict(g)
        p.update(graded_by="HAND", head=None, unreviewed=False, day=DAY, grade="UNTESTED", record=None, also=[], strength=None,
                 note=g["note"] + " | superseded by %s-M14" % old)
        s3.append({"file": fn, "event": p})
        s3.append({"file": fn, "event": {"ev": "GRADE", "row": old + "-M14", "against": "C9-P3h2", "grade": "UNTESTED", "record": None, "also": [],
                                         "day": DAY, "graded_by": "HAND", "head": None, "unreviewed": False, "strength": None,
                                         "note": "a hand re-cut, not yet run against a record"}})
    # step 4 — four guarded successors and a pointer on each old row
    s4 = []
    for old, new_id, guard in SUCCESSORS:
        fn, o = rows[old]
        chk = dict(o["check"])
        chk["when"] = {"serial_has": guard}
        new = dict(o)
        new.update(id=new_id, check=chk, provenance={"class": "HAND"},
                   note="a guarded successor of %s: its check applies only on a boot whose serial prints %r (C9-IP4 F4)" % (old, guard))
        s4.append({"file": fn, "event": new})
    for old, new_id, _guard in SUCCESSORS:
        fn = rows[old][0]
        gs = [(a, g) for (r, a), (_f, g) in _latest_grades(d, {old}).items()]
        for _a, g in gs:
            p = dict(g)
            p.update(graded_by="HAND", head=None, unreviewed=False, day=DAY, note=g["note"] + " | superseded by %s (guarded)" % new_id)
            s4.append({"file": fn, "event": p})
        s4.append({"file": fn, "event": {"ev": "GRADE", "row": new_id, "against": "C9-IP4", "grade": "UNTESTED", "record": None, "also": [], "day": DAY,
                                         "graded_by": "HAND", "head": None, "unreviewed": False, "strength": None,
                                         "note": "a guarded successor, not yet joined against a record"}})
    return [("batch", s1), ("regrades", s2), ("recuts", s3), ("successors", s4)]


def counts(d):
    """(files, events, rows, grades) of the store folder at d, taken by `store.py --check`'s own line."""
    r = subprocess.run([sys.executable, STORE_PY, "--check", "--store", d, "--root", REPO], capture_output=True, text=True, cwd=REPO)
    if r.returncode != 0:
        return None, r.stdout.strip()
    parts = r.stdout.split("CHECK GREEN: ")[1].split(";")[0].split(", ")
    return tuple(int(p.split(" ")[0]) for p in parts), r.stdout.strip()


def apply_step(d, events, root=None):
    """Land one step through `store.py --append-batch` (the store's own writer). Returns (rc, output)."""
    fd, path = tempfile.mkstemp(prefix="m14-events-", suffix=".jsonl")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            for e in events:
                fh.write(json.dumps(e, ensure_ascii=False) + "\n")
        r = subprocess.run([sys.executable, os.path.join(root or REPO, "tools", "contract", "store.py"), "--append-batch", path,
                            "--store", d, "--root", root or REPO], capture_output=True, text=True, cwd=root or REPO)
        return r.returncode, (r.stdout + r.stderr).strip()
    finally:
        os.unlink(path)


# ======================================================================================================================
def run_one(mod, cls, name, store_dir):
    """Run ONE named test through unittest's own runner with the modules' `STORE` and the store tool's default store both pointed at
    store_dir (the four IP1 tests read the store through S.load()); returns (ok, why)."""
    mods = [__import__(m) for m in (IP1, IP2, IP5)]
    saved = [m.STORE for m in mods]
    saved_default = S.DEFAULT_STORE
    for m in mods:
        m.STORE = store_dir
    S.DEFAULT_STORE = store_dir
    try:
        res = unittest.TestResult()
        unittest.TestLoader().loadTestsFromName("%s.%s.%s" % (mod, cls, name)).run(res)
    finally:
        for m, s in zip(mods, saved):
            m.STORE = s
        S.DEFAULT_STORE = saved_default
    ok = res.wasSuccessful() and res.testsRun == 1 and not res.skipped
    why = "" if ok else (" | ".join((t[1].strip().splitlines() or ["?"])[-1][:200] for t in res.failures + res.errors)
                         or "not run: %d run, %d skipped" % (res.testsRun, len(res.skipped)))
    return ok, why


import test_c9_maint13_pins_follow_the_seed as M13  # noqa: E402  (its ELEVEN, its growth variants and its seam, for the plants below)

NAMED = FOUR + TENTH + M13.ELEVEN
NEW_FILES = {"linux-6.8.12-m14-road.jsonl", "linux-6.8.12-m14-timer.jsonl"}


def kinds(events):
    """({"ROW": n, "GRADE": n, "PIN": n, ...}, set of file names) of one step's event list."""
    c = {}
    for e in events:
        c[e["event"]["ev"]] = c.get(e["event"]["ev"], 0) + 1
    return c, {e["file"] for e in events}


def named_red(d):
    """The named tests that are NOT green on the store folder d, with the last line of each failure."""
    bad = []
    for mod, cls, name in NAMED:
        ok, why = run_one(mod, cls, name, d)
        if not ok:
            bad.append("%s: %s" % (name, why))
    return bad


class TestA2TheWholePassIsGreen(unittest.TestCase):
    """The pass built above, landed step by step on a scratch copy of the store as found; after each step the store's own check is GREEN with
    the counts of the store as found plus the step's own lines, and every named test is green; then the four steps in ONE batch."""

    def setUp(self):
        self.tmp, self.d = scratch_copy()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_each_step_lands_lawfully_and_leaves_every_named_test_green(self):
        base, out = counts(self.d)
        self.assertIsNotNone(base, out)
        have = list(base)
        for label, events in build_pass(self.d):
            c, files = kinds(events)
            new_files = len([f for f in files if not os.path.isfile(os.path.join(self.d, f))])
            rc, msg = apply_step(self.d, events)
            self.assertEqual(rc, 0, "%s: %s" % (label, msg))
            have = [have[0] + new_files, have[1] + len(events), have[2] + c.get("ROW", 0), have[3] + c.get("GRADE", 0)]
            got, out = counts(self.d)
            self.assertEqual(got, tuple(have), "%s: %s" % (label, out))
            self.assertEqual(named_red(self.d), [], label)

    def test_the_four_steps_in_one_batch_leave_every_named_test_green(self):
        base, _out = counts(self.d)
        steps = build_pass(self.d)
        allev = [e for _l, evs in steps for e in evs]
        rc, msg = apply_step(self.d, allev)
        self.assertEqual(rc, 0, msg)
        c, _f = kinds(allev)
        self.assertEqual(counts(self.d)[0], (base[0] + len(NEW_FILES), base[1] + len(allev), base[2] + c.get("ROW", 0), base[3] + c.get("GRADE", 0)))
        self.assertEqual(named_red(self.d), [])

    def test_the_pass_does_what_the_plan_says_it_does(self):
        # the properties of each step, read from the grown store's fold (the named tests are green BECAUSE these moved, not by luck)
        steps = dict(build_pass(self.d))
        for label in STEPS:
            self.assertEqual(apply_step(self.d, steps[label])[0], 0, label)
        st = S.Store(self.d, REPO).load()
        fold = {f["id"]: f for f in S.fold(st)}
        haiku = {i for i, f in fold.items() if f["row"]["provenance"].get("head") == "haiku"}
        self.assertTrue(haiku and not any(fold[i]["unreviewed"] for i in haiku))                       # every cheap flag replaced
        draws = [i for i, f in fold.items() if f["row"]["nondeterministic"] and i.startswith("LX68-M14")]
        self.assertEqual(draws, ["LX68-M14ROAD-R4", "LX68-M14TIMER-R3"])                               # the pass carries a draw row a family, each with its note
        self.assertTrue(all(fold[i]["row"]["note"].strip() for i in draws))
        self.assertEqual((fold["LX68-PIC-R10"]["grade"], fold["LX68-PIC-R10"]["strength"]), ("CONFIRMED", "INDIRECT"))
        for n in MISCUT_IDS:
            old, new = fold["LX68-PCI-E%d" % n], fold["LX68-PCI-E%d-M14" % n]
            self.assertEqual(old["per_record"]["C9-P3h1"], "UNTESTED")                                  # the old row stays UNTESTED
            self.assertEqual(new["row"]["provenance"], {"class": "HAND"})
        for oldid, newid, guard in SUCCESSORS:
            self.assertEqual(fold[newid]["row"]["check"]["when"], {"serial_has": guard})
            self.assertEqual(fold[oldid]["grade"], "CONFIRMED")                                         # the old row kept
            self.assertNotIn("when", fold[oldid]["row"]["check"])


class TestA2TheScratchIsTheSeedWhateverTheRealStoreHolds(unittest.TestCase):
    """RE-MINT 1: the scratch is the seed prefix and the pass lands on it green WHILE THE REAL STORE ALREADY HOLDS THE PASS. The real store is
    simulated by a DECOY folder (the seed prefix with the whole pass landed on it: a fifth file, the pass's own ids, grades past the seed) that
    the IP1 module's `STORE` is pointed at for the duration; a plant shows the leak check and the refusal both FAIL when the scratch is a copy."""

    def setUp(self):
        self.tmp0, base = scratch_copy()
        self.addCleanup(shutil.rmtree, self.tmp0, ignore_errors=True)
        steps = build_pass(base)
        rc, msg = apply_step(base, [e for _l, evs in steps for e in evs])
        self.assertEqual(rc, 0, msg)
        self.decoy = base                                   # holds every id the pass builds
        self.assertTrue(scratch_leaks(self.decoy), "the decoy must differ from a clean scratch, or it decoys nothing")
        self.saved = _ip1.STORE
        _ip1.STORE = self.decoy
        self.addCleanup(setattr, _ip1, "STORE", self.saved)

    def test_a_clean_scratch_is_built_from_a_real_store_that_already_holds_the_pass(self):
        tmp, d = scratch_copy()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.assertEqual(scratch_leaks(d), [])
        before, _o = counts(d)
        allev = [e for _l, evs in build_pass(d) for e in evs]
        rc, msg = apply_step(d, allev)
        self.assertEqual(rc, 0, msg)                       # no DUPLICATE-ID: the scratch never held the decoy's ids
        c, _f = kinds(allev)
        self.assertEqual(counts(d)[0], (before[0] + len(NEW_FILES), before[1] + len(allev), before[2] + c.get("ROW", 0), before[3] + c.get("GRADE", 0)))
        self.assertEqual(named_red(d), [])

    def test_plant_a_scratch_copied_from_the_real_files_leaks_and_meets_its_own_ids(self):
        tmp, d = copy_the_real_store(self.decoy)
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        leaks = scratch_leaks(d)
        self.assertTrue(any("not a seed file" in x for x in leaks) and any("not the seed's bytes" in x for x in leaks), leaks)
        rc, msg = apply_step(d, [e for _l, evs in build_pass(d) for e in evs])
        self.assertNotEqual(rc, 0)
        self.assertIn("DUPLICATE-ID", msg)

    def test_the_leak_check_is_green_on_the_clean_scratch_beside_the_planted_red(self):
        tmp, d = scratch_copy()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        ptmp, pd = copy_the_real_store(self.decoy)
        self.addCleanup(shutil.rmtree, ptmp, ignore_errors=True)
        self.assertEqual((scratch_leaks(d) == [], scratch_leaks(pd) == []), (True, False))


class TestA3RedBesideGreenOnTheFour(unittest.TestCase):
    """Each of the four IP1 tests, and from RE-MINT 2 the tenth (the draw-row pin): its green control on the unedited copy beside a RED under each edit that touches what it asserts, the
    cells written BY HAND below before they were run (rule 16: a check that reads its own answer cannot fail); every other cell is printed."""

    T344, T355, T364, T380 = (n for _m, _c, n in FOUR)
    T348 = TENTH[0][2]

    @staticmethod
    def _edit(d, fn, change):
        path = os.path.join(d, fn)
        with open(path, encoding="utf-8") as fh:
            ls = fh.read().split("\n")[:-1]
        ls = change(ls)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(ls) + "\n")

    @staticmethod
    def _is(ln, ev, key, val):
        e = json.loads(ln)
        return e.get("ev") == ev and e.get(key) == val

    @classmethod
    def edits(cls):
        PIC, PCI, CLK = "linux-6.8-pic-i8259.jsonl", "linux-6.8-pci-direct.jsonl", "linux-6.8-clock.jsonl"
        is_ = cls._is

        def without(d, fn, rid):
            cls._edit(d, fn, lambda ls: [ln for ln in ls if not is_(ln, "ROW", "id", rid) and not is_(ln, "GRADE", "row", rid)])

        def extra_row(d):
            def ch(ls):
                i = next(k for k, ln in enumerate(ls) if is_(ln, "ROW", "id", "LX68-PCI-E1"))
                e = json.loads(ls[i]); e["id"] = "LX68-PCI-E1X"
                ls.insert(i + 1, json.dumps(e, ensure_ascii=False)); return ls
            cls._edit(d, PCI, ch)

        def edit_quote(d):
            def ch(ls):
                i = next(k for k, ln in enumerate(ls) if is_(ln, "GRADE", "row", "LX68-PIC-R3"))
                e = json.loads(ls[i]); e["record"]["quote"] = e["record"]["quote"].replace("exits=14", "exits=15"); ls[i] = json.dumps(e, ensure_ascii=False); return ls
            cls._edit(d, PIC, ch)

        def edit_note(d):
            def ch(ls):
                i = next(k for k, ln in enumerate(ls) if is_(ln, "GRADE", "row", "LX68-PCI-E3") and json.loads(ln)["against"] == "C9-P3h1")
                e = json.loads(ls[i]); e["note"] = "x" + e["note"]; ls[i] = json.dumps(e, ensure_ascii=False); return ls
            cls._edit(d, PCI, ch)

        def drop_grade(d, fn, rid, against):
            cls._edit(d, fn, lambda ls: [ln for ln in ls if not (is_(ln, "GRADE", "row", rid) and json.loads(ln)["against"] == against)])

        def moved(d):
            def ch(ls):
                ls[0], ls[1] = ls[1], ls[0]; return ls
            cls._edit(d, PIC, ch)

        def append(d, fn, ev):
            with open(os.path.join(d, fn), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(ev, ensure_ascii=False) + "\n")

        def redefine(d):
            with open(os.path.join(d, PCI), encoding="utf-8") as fh:
                row = next(json.loads(ln) for ln in fh if is_(ln, "ROW", "id", "LX68-PCI-E3"))
            append(d, PCI, row)

        def loosen(d):
            with open(os.path.join(d, PIC), encoding="utf-8") as fh:
                g = next(json.loads(ln) for ln in fh if is_(ln, "GRADE", "row", "LX68-PIC-R1"))
            g.update(grade="UNTESTED", record=None, also=[], strength=None, graded_by="HAND", head=None, unreviewed=False, note="a loosening")
            append(d, PIC, g)

        def draw_row(d, rid, note):
            """Append a ROW to the clock file: a copy of the seed row R1 as a draw row (nondeterministic true) with the given note."""
            with open(os.path.join(d, CLK), encoding="utf-8") as fh:
                row = next(json.loads(ln) for ln in fh if is_(ln, "ROW", "id", "LX68-CLK-R1"))
            row.update(id=rid, nondeterministic=True, note=note)
            append(d, CLK, row)

        def seed_to_draw(d):
            def ch(ls):
                i = next(k for k, ln in enumerate(ls) if is_(ln, "ROW", "id", "LX68-CLK-R14"))
                e = json.loads(ls[i]); e["nondeterministic"] = True; ls[i] = json.dumps(e, ensure_ascii=False); return ls
            cls._edit(d, CLK, ch)

        return (("drop-r3-row", lambda d: without(d, PIC, "LX68-PIC-R5")), ("drop-r4-row", lambda d: without(d, PCI, "LX68-PCI-E7")),
                ("drop-miscut", lambda d: without(d, PCI, "LX68-PCI-E3")), ("extra-row", extra_row), ("edit-quote", edit_quote),
                ("edit-note", edit_note), ("drop-grade-r4", lambda d: drop_grade(d, PCI, "LX68-PCI-E1", "C9-P3h1")),
                ("drop-grade-r3", lambda d: drop_grade(d, PIC, "LX68-PIC-R3", "C9-P3f")), ("moved", moved),
                ("redefine-row", redefine), ("loosen-grade", loosen),
                ("draw-noted", lambda d: draw_row(d, "LX68-CLK-X1", "a draw: the allocator address this fixture row reads")),
                ("draw-no-note", lambda d: draw_row(d, "LX68-CLK-X2", "")), ("draw-blank-note", lambda d: draw_row(d, "LX68-CLK-X3", "   ")),
                ("seed-to-draw", seed_to_draw), ("draw-redefines-seed", lambda d: draw_row(d, "LX68-CLK-R1", "a draw: a later event turns a seed row into one")))

    # BY HAND, written from what each test asserts, before the matrix was run: the cells that MUST be red. The rest are printed.
    MUST_RED = {
        T344: {"drop-r3-row", "drop-r4-row", "drop-miscut", "extra-row", "drop-grade-r4", "drop-grade-r3", "redefine-row", "loosen-grade"},
        T355: {"drop-r3-row", "edit-quote", "drop-grade-r3", "loosen-grade"},
        T364: {"drop-miscut", "edit-note", "redefine-row"},
        T380: {"drop-r4-row", "drop-miscut", "drop-grade-r4", "redefine-row"},
        # RE-MINT 2, by hand: the draw pin reds under an appended draw row with an empty or blank note, a seed row turned into a draw in place,
        # and a later ROW that redefines a seed id as a draw; it stays GREEN under an appended draw row WITH a note (MUST_GREEN below). The run
        # showed one red more than written: "redefine-row" (a ROW event redefining a seed id) reds it too, by the same no-redefinition assert.
        T348: {"draw-no-note", "draw-blank-note", "seed-to-draw", "draw-redefines-seed"},
        # WRONG PREDICTION, KEPT: "extra-row" was written into T380's set and the run showed it green. An extra row among the seed rows moves the
        # pci file's last SEED line (line 62, the HARVEST H-PCI-H4) out of the prefix, not a round-4 grade, so every round-4 row keeps its two
        # grades. T344 reads the same cell RED because the extra row is itself a cheap-head row (41 rows, not 40).
    }
    MUST_GREEN = {T348: {"draw-noted"}}
    _M = {}

    @classmethod
    def matrix(cls):
        if not cls._M:
            for mod, klass, name in FIVE:
                cells = {}
                tmp, d = scratch_copy()
                try:
                    cells["control"] = run_one(mod, klass, name, d)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
                for label, edit in cls.edits():
                    tmp, d = scratch_copy()
                    try:
                        edit(d)
                        cells[label] = run_one(mod, klass, name, d)
                    finally:
                        shutil.rmtree(tmp, ignore_errors=True)
                cls._M[name] = cells
        return cls._M

    def test_each_of_the_four_is_green_on_the_unedited_copy(self):
        for name, cells in self.matrix().items():
            self.assertTrue(cells["control"][0], (name, cells["control"][1]))

    def test_each_of_the_four_is_red_under_the_edits_that_touch_what_it_asserts(self):
        for name, cells in self.matrix().items():
            for label in sorted(self.MUST_RED[name]):
                self.assertFalse(cells[label][0], "%s must be RED under %r" % (name, label))

    def test_the_draw_pin_stays_green_beside_its_reds(self):
        m = self.matrix()
        for name, labels in self.MUST_GREEN.items():
            for label in sorted(labels):
                self.assertTrue(m[name][label][0], "%s must stay GREEN under %r: %s" % (name, label, m[name][label][1]))

    def test_no_one_of_the_four_is_inert(self):
        for name, cells in self.matrix().items():
            self.assertTrue(self.MUST_RED[name], name)
            self.assertTrue(any(not ok for lab, (ok, _w) in cells.items() if lab != "control"), "%s shows no red cell (it cannot fail)" % name)

    def test_the_matrix_is_printed_for_the_record(self):
        m = self.matrix()
        labels = ["control"] + [l for l, _ in self.edits()]
        rows = ["%-88s %s" % (n, " ".join("%-6s" % ("green" if m[n][l][0] else "RED") for l in labels)) for _mod, _c, n in FIVE]
        sys.stderr.write("\nA3 MATRIX (the four IP1 cheap-row tests and the tenth, the draw pin); columns: %s\n%-88s %s\n%s\n" % (
            ", ".join("%d=%s" % (i, l) for i, l in enumerate(labels)), "test", " ".join("%-6s" % i for i in range(len(labels))), "\n".join(rows)))


class TestA3TheFiveGrowthTestsRedUnderAMiscount(unittest.TestCase):
    """The five C9-MAINT-13 growth tests the other way round: each is green as written and RED when its variant adds one event more than the
    test says it adds (a plant, run through unittest's own runner), so a count that stopped being compared would show here."""

    NAMES = ("test_the_unedited_copy_is_the_control", "test_growth_a_a_new_family_file", "test_growth_b_a_hand_grade_on_a_seed_row",
             "test_growth_c_a_guarded_successor_row_in_the_clock_file", "test_growth_a_b_and_c_together")

    @staticmethod
    def _extra(d):
        """One more lawful event: an UNTESTED grade on a seed row against a record set of its own."""
        g = {"ev": "GRADE", "row": "LX68-CLK-R16", "against": "C9-M14-PLANT", "grade": "UNTESTED", "record": None, "also": [], "day": DAY,
             "graded_by": "HAND", "head": None, "unreviewed": False, "strength": None, "note": "a plant: one event more than the test counts"}
        with open(os.path.join(d, "linux-6.8-clock.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(g) + "\n")

    def _run(self, name, plant):
        saved = (M13.GROWTHS, M13.scratch_store)
        seed_tmp, seed_dir = scratch_copy()               # the growth tests copy M13.STORE: point it at the seed prefix, not the real store
        saved_store = M13.STORE
        M13.STORE = seed_dir
        try:
            if plant == "variant":
                M13.GROWTHS = tuple((l, (lambda f: (lambda d: (f(d), self._extra(d))))(f)) for l, f in saved[0])
            elif plant == "copy":                     # the control's own variant is none: its plant is a copy that is one event off the real store
                def off_by_one(*changes):
                    tmp, d = saved[1](*changes)
                    self._extra(d)
                    return tmp, d
                M13.scratch_store = off_by_one
            res = unittest.TestResult()
            unittest.TestLoader().loadTestsFromName("test_c9_maint13_pins_follow_the_seed.TestA2GreenUnderGrowth." + name).run(res)
        finally:
            M13.GROWTHS, M13.scratch_store = saved
            M13.STORE = saved_store
            shutil.rmtree(seed_tmp, ignore_errors=True)
        return res.wasSuccessful() and res.testsRun == 1

    def test_each_growth_test_is_green_as_written(self):
        for name in self.NAMES:
            self.assertTrue(self._run(name, None), name)

    def test_each_growth_test_is_red_when_the_variant_miscounts_by_one(self):
        for name in self.NAMES:
            plant = "copy" if name == self.NAMES[0] else "variant"
            self.assertFalse(self._run(name, plant), "%s must be RED under a one-event miscount (%s)" % (name, plant))


class TestZTheRealStoreIsNotWritten(unittest.TestCase):
    def test_every_file_of_planning_contracts_is_the_one_this_module_started_with(self):
        self.assertEqual(_files_sha(STORE), REAL_BEFORE)


if __name__ == "__main__":
    unittest.main()
