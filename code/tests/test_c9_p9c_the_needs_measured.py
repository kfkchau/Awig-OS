# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification · machine register.
# C9 P9c — THE NEEDS MEASURED ON THE LAB BODY (planning/exec/C9-P9c-THE-NEEDS-MEASURED-ON-THE-LAB-BODY.md,
# whole-file sha256 790b56ac8663cdb9; archi's countersign at board :6282). Vocabulary is OS-architecture and
# measurement: a unit-cost instrument grown from the journey driver, run on the Linux carrier and on the lab body
# (one nested qemu at a time), spread across runs, planted failures that must move the reading, measured rows
# entered through the ordinary gate in a test world. Tools and tests only: no src/awigos/body, no founding.
# NON-GOAL: no offensive capability. Validate by running and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P9c — the unit cost of a protected function's operations in each cell that has a performer, and the needs
file that turns it into rows P9b's reader accepts.

THE MEASUREMENT RUNS ON BOTH PERFORMERS. `measure_unit` is the one function that takes a reading: it builds a
disposable full kernel, decides a stated mix of REAL operations through the cell's performer (the master gate,
or the region gate over a sealed bundle) and returns the microseconds per decided operation and the canonical
bytes the record appended per decided operation. On the Linux carrier tools/bench/needs.py calls it directly; on
the lab body the same function runs under AWIGOS_RUNMOD=<this module>.<class> and prints one P9CFIG line. No body
code is edited for timing (the journey driver's own rule).

THE CELLS THAT HAVE A PERFORMER (A0 iii): (live-open, full-row) = the master gate, `Gate.execute`;
(sealed-set, full-row) = the region gate, `RegionGate.execute` over `Views.region_bundle` / `region.open_region`.
The chained-stamp trace, the replayed and cast answers and the winter keeper are not built, so no performer
exists to measure for them and the instrument never writes a number for such a cell.

THE FIXTURE FUNCTIONS are plainly synthetic: a function here is only a stated weighted list of real
operations. The rate (operations per second) that turns a unit cost into a need is the OWNER'S number; the
instrument takes it as an argument and the fixtures use a plainly synthetic one.

THE GUEST PARTS skip without the pinned guest, as test_c9_p7b_journey's body class does.
"""

import hashlib
import json
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
if HERE not in sys.path:
    sys.path.append(HERE)

import test_c7_p8_numbers as p8                                    # noqa: E402 — performer(), machine_basis()

FIG_MARKER = "P9CFIG"
MODNAME = "test_c9_p9c_the_needs_measured"

#: A decided operation's mix, per fixture function: (operation, weight) pairs, REAL code-registered operations
#: read from the gate's registry (boot.py `_register_bootstrap`), each decided at the mother region as well as at
#: the master gate (A0 iii). One pass of the weights is one cycle.
FUNCTIONS = {
    "core": [("WRITE-ACTIVITY", 2), ("CREATE-INFO", 1), ("READ", 1)],
    "recording": [("CREATE-INFO", 1)],
}
#: the cells that have a performer today -> which performer decides them
PERFORMERS = {"live-open/full-row": "master", "sealed-set/full-row": "region"}
K_OPS = 40            # decided operations per run (a whole number of cycles of every fixture function)
WARM_CYCLES = 1       # one untimed pass of the mix before the timed span
SPIN_FACTOR = 3       # the planted spin is this many times the clean unit time, measured in the same boot
PLANT_RAISE_FLOOR = 0.75   # the lab's recorded spread is +-25 % (MAINT-2 Q2): a plant must raise by this share of its spin


class NoPerformer(Exception):
    """The cell has no performer in this tree (never a number, never a fake one)."""


def cell_safe(cell):
    return cell.replace("/", "__")


def _calls(function, k, offset=0):
    """The deterministic list of k (operation, params) decided operations of `function`'s mix."""
    mix = FUNCTIONS[function]
    cycle = [op for op, w in mix for _ in range(w)]
    out = []
    for i in range(k):
        op = cycle[i % len(cycle)]
        n = offset + i
        if op == "WRITE-ACTIVITY":
            params = {"about": "p9c-%d" % n, "data": {"note": "unit-cost probe"}}
        elif op == "CREATE-INFO":
            params = {"content": "p9c-info-%d" % n}
        else:
            params = {"object": "p9c-object"}
        out.append((op, params))
    return out


class _PlantedPerformer:
    """A PLANT-ONLY copy of a performer: the same `execute`, preceded by a busy spin of a stated number of
    microseconds. It exists only so the instrument can be shown to move when a cell is made heavier."""

    def __init__(self, inner, spin_us):
        self.inner, self.spin_us = inner, spin_us

    def execute(self, name, actor, params=None):
        end = time.perf_counter() + self.spin_us / 1e6
        while time.perf_counter() < end:
            pass
        return self.inner.execute(name, actor, params)



def emit_fig(fig):
    """The body's channel back to the host: one line on serial. On the Linux carrier (an ordinary unittest run)
    nothing is printed."""
    if p8.performer() != "body":
        return
    sys.stdout.write(FIG_MARKER + " " + json.dumps(fig, sort_keys=True) + "\n")
    sys.stdout.flush()


def parse_fig(serial):
    """The last P9CFIG object in a serial text (the marker may follow unittest's verbose prefix), or None."""
    found = None
    for line in serial.splitlines():
        i = line.find(FIG_MARKER + " ")
        if i >= 0:
            try:
                found = json.loads(line[i + len(FIG_MARKER) + 1:].strip())
            except ValueError:
                pass
    return found


# ---------------------------------------------------------------------------------------------------
# THE BODY RUNMODS — AWIGOS_RUNMOD=test_c9_p9c_the_needs_measured.<name>. One class per (function, cell) and
# one planted class per cell: a boot carries no argument, so the class name carries them. The SAME classes
# run unchanged on the Linux carrier as ordinary unittests.
# ---------------------------------------------------------------------------------------------------
def body_runmod(function, cell, planted=False):
    return "%s.TestBodyNeeds%s_%s_%s" % (MODNAME, "Planted" if planted else "", function, cell_safe(cell).replace("-", "_"))



# ---------------------------------------------------------------------------------------------------
# THE GUEST BOOT — the one nested boot this module owns (A1 body arm; used by tools/bench/needs.py and by the
# guest-gated test below). Locked and own-pid, exactly tests/body_boot_guard.py's shape.
# ---------------------------------------------------------------------------------------------------
_SSH = ["<SSH-INVOCATION>", "-i", os.path.expanduser("<KEYPATH>"), "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15",
        "-o", "BatchMode=yes", "<GUEST>"]
_QEMU = "qemu-system-x86_64 -cpu qemu64 -display none -no-reboot -m 256 -rtc base=utc"
_WD = "/tmp/p9c-needs"


def _boot(out, img, tag, wd=_WD, wait_s=300):
    """Boot the body in a NESTED qemu (sealed image as -initrd, `img` as an IDE disk), detached with serial to a
    file, poll for BODY-HALT, return the serial text. One nested boot at a time (the guest lock); the boot's OWN
    qemu is stopped by pid after the read."""
    import subprocess
    import body_boot_guard as _bbg   # noqa: E402  one body boot at a time; cleanup stops only its own
    ser = "%s/serial-%s.txt" % (wd, tag)
    run = "%s/run-%s.sh" % (wd, tag)
    pf = "%s/qemu-%s.pid" % (wd, tag)
    body = ("#!/bin/bash\nrm -f %s\n"
            "exec %s -pidfile %s -serial file:%s -kernel %s/body.img -initrd %s/sealed.img "
            "-drive file=%s,format=raw,if=ide,index=0 </dev/null >/dev/null 2>&1\n"
            % (ser, _QEMU, pf, ser, out, out, img))
    launch = ("cat > %s <<'EOS'\n%sEOS\nchmod +x %s; " % (run, body, run) + _bbg.launch_locked(run, wait_s + 60, pf))
    subprocess.run(_SSH + [launch], capture_output=True, timeout=40)
    _bbg.await_start(_SSH, pf)   # the ceiling starts once THIS boot holds the lock and has started
    deadline = time.time() + wait_s
    while time.time() < deadline:
        r = subprocess.run(_SSH + ["grep -q BODY-HALT %s 2>/dev/null && echo HALTED || true" % ser],
                           capture_output=True, timeout=25)
        if b"HALTED" in r.stdout:
            break
        time.sleep(2)
    r = subprocess.run(_SSH + ["cat %s 2>/dev/null; %s" % (ser, _bbg.kill_own(pf))], capture_output=True, timeout=40)
    return r.stdout.decode(errors="replace").replace("\r", "")


def _guest_reachable():
    import subprocess
    if os.environ.get("AWIGOS_GUEST_BLOCKED") == "1":
        return False
    try:
        r = subprocess.run(_SSH + ["uname -r; command -v qemu-system-x86_64 >/dev/null && echo QEMU"],
                           capture_output=True, timeout=25)
    except Exception:
        return False
    out = r.stdout.decode(errors="replace")
    return r.returncode == 0 and "6.8.0-134-generic" in out and "QEMU" in out


GUEST = False
if __name__ != "__main__" and p8.performer() == "linux":
    GUEST = _guest_reachable()


# ===================================================================================================
# THE HOST TESTS (Linux carrier). The instrument's pure logic lives in tools/bench/needs.py, which the body
# does not carry; it is imported only here, inside the host classes.
# ===================================================================================================
import shutil                                                      # noqa: E402

BASE_REV = "1ee49c5263fc304d3438002df4bd06d7f6351c3c"   # HEAD immediately before this unit's own edits (autosync 2026-10-05 08:25:34)
#: THE CLOSED RANGE this unit's "no body, founding, kernel or driver file changed" property is about (C9-P3e-A RE-MINT 1,
#: archi :6397): the unit's last-touch commit, found from the board's close line (:6371, read 2026-10-05 10:04) and the git
#: log. An open-ended diff against the live tree is a forever-claim that every later lawful unit falsifies.
LANDED_REV = "fa6a5019c14dafb378fd1839527c7d461d64c323"
#: The first commit of C9-P3e-A's body edit (src/awigos/body/vmx.c, pmm.c, body.h): the plant's range runs over it and must red.
PLANT_REV = "d9bae40028466a15d8ce9a11a61b7aa432a5ab5d"
RANGE_PATHS = ["src/awigos/body", "src/awigos/founding", "src/awigos/kernel", "tools/bench/journey.py", "tools/bench/bench_body.py",
               "tests/test_c9_p7b_journey.py"]
EVID_NAME = "C9-P9c-THE-NEEDS-MEASURED-ON-THE-LAB-BODY"
CELL_MASTER, CELL_REGION, CELL_NONE = "live-open/full-row", "sealed-set/full-row", "replayed/chained-stamp"

ANSWER_TIERS = ["live-open", "live-held", "sealed-set", "replayed", "cast"]
TRACE_TIERS = ["full-row", "chained-stamp", "boot-event", "named-silence"]
MINIMUM = {"live-open": "full-row", "live-held": "full-row", "sealed-set": "full-row",
           "replayed": "chained-stamp", "cast": "boot-event"}


def _needs():
    tools = os.path.join(REPO, "tools", "bench")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import needs                                                   # noqa: E402 — tools/bench/needs.py
    return needs


_MEMO = {}


def _unit_runs(function, cell, n=5, stable=True):
    """n genuine Linux runs, run files written under a throwaway folder; returns (runs with shas, the folder).
    With `stable`, up to four whole sets are taken until one passes the instrument's own H4 verdict, because the
    carrier is a shared host and a single set can hold one interfered run; the last set is returned either way
    and callers that need a measured verdict check it."""
    nd = _needs()
    d = tempfile.mkdtemp(prefix="p9c_runs_")
    runs = nd.run_linux(function, cell, n, d)
    for _ in range(3 if stable else 0):
        if nd.verdict([r["unit_us"] for r in runs])["measured"]:
            break
        runs = nd.run_linux(function, cell, n, d)
    return runs, d


def _memo_runs(function, cell):
    """One stable run set per (function, cell) for the whole module (the genuine clean readings the tests share)."""
    if (function, cell) not in _MEMO:
        _MEMO[(function, cell)] = _unit_runs(function, cell)
    return _MEMO[(function, cell)][0]


def tearDownModule():
    for _runs, d in _MEMO.values():
        shutil.rmtree(d, True)
    _MEMO.clear()
    if GUEST:
        import subprocess
        import body_boot_guard as _bbg
        subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120)


class HostCase(unittest.TestCase):
    def setUp(self):
        self._dirs = []
        self.addCleanup(lambda: [shutil.rmtree(d, True) for d in self._dirs])

    def runs(self, function, cell, n=5):
        """A fresh stable set (not the shared one): for tests that move or compare readings."""
        runs, d = _unit_runs(function, cell, n)
        self._dirs.append(d)
        return runs

    def shared(self, function, cell):
        return _memo_runs(function, cell)


# ---------------------------------------------------------------------------------------------------- A1
class TestA1TheInstrument(HostCase):



    def test_the_cli_needs_at_least_five_runs(self):
        nd = _needs()
        d = tempfile.mkdtemp(prefix="p9c_evid_")
        self._dirs.append(d)
        with self.assertRaises(AssertionError):
            nd.measure_cell("core", CELL_MASTER, "linux", 4, tag="t", evid=d)



# ---------------------------------------------------------------------------------------------------- H4
class TestH4Verdict(unittest.TestCase):
    def test_measured_only_inside_the_bound_and_with_five_runs(self):
        nd = _needs()
        self.assertTrue(nd.verdict([100, 110, 120, 130, 170])["measured"])           # ratio exactly 1.7
        v = nd.verdict([100, 110, 120, 130, 171])
        self.assertFalse(v["measured"])
        self.assertEqual(v["word"], "unstable")
        self.assertFalse(nd.verdict([100, 100, 100, 100])["measured"])               # n = 4
        self.assertIn("too few", nd.verdict([100, 100, 100, 100])["word"])
        self.assertFalse(nd.verdict([])["measured"])
        self.assertFalse(nd.verdict([0, 1, 1, 1, 1])["measured"])
        self.assertEqual(nd.MAX_OVER_MIN, 1.7)



# ---------------------------------------------------------------------------------------------------- A2
class TestA2ThePlants(HostCase):
    @staticmethod
    def median(runs):
        return sorted(r["unit_us"] for r in runs)[len(runs) // 2]



    def test_plant_d_a_cell_without_a_performer_is_written_unmeasured_never_a_number(self):
        nd = _needs()
        d = tempfile.mkdtemp(prefix="p9c_np_")
        self._dirs.append(d)
        for cell in (CELL_NONE, "cast/boot-event", "live-held/full-row"):
            f = nd.measure_cell("core", cell, "linux", tag="t", evid=d)
            leaves = f["cells"][cell]["needs"]
            for res in ("processing", "storage"):
                self.assertEqual(leaves[res], {"value": None, "measured": False, "mix": "no performer"}, (cell, res))
            self.assertFalse(f["cells"][cell]["reading"]["performer_exists"])
        self.assertEqual([f for _r, _d2, fs in os.walk(d) for f in fs if f.startswith("run-")], [])


# ---------------------------------------------------------------------------------------------------- A3
def _file_for(function, readings_by_cell, performer="linux"):
    nd = _needs()
    return nd.build_file(function, performer, [readings_by_cell[c] for c in sorted(readings_by_cell)], nd.DEFAULT_RATE)



def _needs_rows(files_by_function, forms_of, drop=()):
    """{function: {form: the cell's needs leaves}} read from the files, by the owner's cell -> form map; `drop`
    names resources left out of every cell (a world whose pack does not hold them)."""
    rows = {}
    for fn, (_prot, forms) in forms_of.items():
        for form, cell in forms:
            leaves = dict(files_by_function[fn]["cells"][cell]["needs"])
            units = dict(leaves.pop("units"))
            for r in drop:
                leaves.pop(r, None)
                units.pop(r, None)
            rows.setdefault(fn, {})[form] = dict(leaves, units=units)
    return rows



# ---------------------------------------------------------------------------------------------------- A5
class TestA5NothingElseMoves(unittest.TestCase):

    @staticmethod
    def _range_files(base, landed):
        import subprocess
        import era_base
        # AWIG-RENAME-BULK: both ends are OLD commits; the pathspecs must name something there, and either layout is read
        # (the same helper C9-P9a and C9-P9b use), so the unchanged-range answer is about files and not about a spelling.
        paths = era_base.require_tracked(base, *RANGE_PATHS, both_layouts=True)
        return subprocess.run(["git", "diff", "--name-only", base, landed, "--"] + paths,
                              cwd=REPO, capture_output=True, text=True)

    def test_the_closed_range_comparison_reds_over_a_range_that_holds_a_body_change(self):
        # PLANT (L19): the SAME comparison over BASE_REV..PLANT_REV (C9-P3e-A's first body edit) must name body files.
        import subprocess
        have = subprocess.run(["git", "cat-file", "-e", PLANT_REV + "^{commit}"], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(have.returncode, 0, "commit %s is absent: a shallow clone cannot hold this plant" % PLANT_REV)
        out = self._range_files(BASE_REV, PLANT_REV)
        self.assertEqual(out.returncode, 0)
        # AWIG-RENAME-BULK: PLANT_REV is an old commit; it names the file under whichever layout that commit holds.
        names = out.stdout.split()
        self.assertTrue("src/awigos/body/vmx.c" in names or "src/body/vmx.c" in names, names)

    def test_the_instrument_imports_the_drivers_and_never_writes_outside_its_folder(self):
        with open(os.path.join(REPO, "tools", "bench", "needs.py")) as f:
            src = f.read()
        self.assertIn("import bench_body as bb", src)
        self.assertNotIn('"src"', src.split("def _seed_from")[0].split("EVID = ")[1].split("\n")[0])
        self.assertEqual(src.count('open(path, "w"'), 1, "one writer: _write_json, to a path under the given folder")


# ---------------------------------------------------------------------------------------------------- guest
@unittest.skipUnless(GUEST, "SKIP BODY-BOOT: the planted pair on the lab body needs the pinned guest (6.8.0-134) + nested qemu over SSH -p 2222")
class TestGuestPlantedPairOnTheBody(unittest.TestCase):
    """ONE nested boot: a clean run and a spun run in the same body process; the planted cell rises by the spin."""

    def test_the_planted_heavier_form_is_heavier_on_the_lab_body(self):
        import subprocess
        sys.path.insert(0, os.path.join(REPO, "tools", "bench"))
        import bench_body as bb
        import body_boot_guard as _bbg
        cell = CELL_MASTER
        tree = os.environ.get("AWIGOS_P9C_TREE", REPO)
        bb_wd = _WD
        subprocess.run(_SSH + ["rm -rf %s && mkdir -p %s" % (bb_wd, bb_wd)], capture_output=True, timeout=30, check=True)
        tar = subprocess.run(["tar", "-czf", "-", "-C", tree, "src", "tests"], capture_output=True, timeout=180, check=True)
        self.addCleanup(lambda: subprocess.run(_SSH + [_bbg.remove_own(_WD)], capture_output=True, timeout=120))
        subprocess.run(_SSH + ["tar -xzf - -C %s" % bb_wd], input=tar.stdout, capture_output=True, timeout=180, check=True)
        out, _txt = bb.build_ledger(wd=bb_wd)
        img = bb.mkdisk("plant", tree=True, runmod=body_runmod("core", cell, planted=True), wd=bb_wd)
        serial = _boot(out, img, "plant", wd=bb_wd)
        self.assertIn("BODY-HALT", serial)
        fig = parse_fig(serial)
        self.assertIsNotNone(fig, serial[-1500:])
        print("GUEST PLANT %s" % json.dumps({k: fig[k] for k in ("spin_us", "raise_us")} | {
            "clean_us": fig["clean"]["unit_us"], "planted_us": fig["planted"]["unit_us"]}))
        self.assertGreater(fig["raise_us"], fig["spin_us"] * PLANT_RAISE_FLOOR)
        self.assertEqual(fig["clean"]["carrier"], "body")


if __name__ == "__main__":
    unittest.main()
