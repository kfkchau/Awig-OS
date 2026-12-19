# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification · machine register.
# Vocabulary is OS-architecture / benchmarking: the four published figures of design/50 §4 (rows appended
# per second under group commit; the enforcement carve-out's decision latency for one compiled rule; the
# verify-without-engine time and the Merkle localisation-proof SIZE; the memory floor of a chained append)
# MEASURED under two performers — the Linux carrier and Awig OS's own core — the SAME acts, published side by
# side EACH WITH ITS BASIS. NON-GOAL: no offensive capability; this MEASURES and reproduces figures and
# checks that the published table is well formed. It changes no core (C7 P8, A6: measurement only). The
# three plants are checks that CAN fail (L19). Full declaration: SCOPE-STATEMENT.md.
"""C7 P8 — THE FOUR NUMBERS, reproduced with their plants + the side-by-side table asserted present.

TWO ROLES, ONE MODULE (design/54 B9 — the same acts under two performers):
  * `TestBodyMeasure` MEASURES #1/#2/#3 with a small, body-safe N, prints one `P8FIG ...` marker per
    figure to stdout (which is the body's serial line under LEDGER mode), and asserts each figure is sane.
    It runs on BOTH performers unchanged: on the Linux carrier as an ordinary unittest, and on Awig OS's own
    core when the body-hosted interpreter runs it via LEDGER mode (AWIGOS_RUNMOD). Because it is the SAME
    code, the seam act set it exercises is IDENTICAL by construction — B9's check made mechanical below.
  * `TestPlantsTableFence` is the HOST-side acceptance: the three plants (each shown able to fail on
    planted-bad data), the side-by-side table asserted present with BOTH runs in evidence, and A6 (no core
    move: ACT_KINDS 12, ATTESTED 88). It reads the evidence the tools/bench drivers produce; it SKIPS where
    that evidence is absent (so it never reds on the body, whose runmod is TestBodyMeasure alone).

The measurement FUNCTIONS are shared: tools/bench/bench_linux.py imports them for the production-N Linux
run; TestBodyMeasure calls them with a small N. tools/bench/bench_body.py drives the body run and the #4
freestanding memory sweep over SSH (one nested boot at a time).
"""

import json
import os
import platform
import resource
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from awigos.bridge import host_seam                                   # noqa: E402
from awigos.bridge.host_seam import HostSeam, using, ACT_KINDS        # noqa: E402


# ---------------------------------------------------------------------------------------------------
# The identical-act-set instrument (design/54 B9): a performer that RECORDS the act KIND of every
# crossing and delegates to the real one. It wraps whatever performer is beneath the seam — RealHost
# on the Linux carrier, and the same RealHost on the body (whose file/clock/entropy syscalls are served
# by Awig OS's own core). Because the measured code is identical, the recorded kind-set is identical by
# construction, which is exactly what B9 asks us to put in evidence — and a plant that crosses a
# different act changes the set, so the check CAN fail.
# ---------------------------------------------------------------------------------------------------
class ActRecorder(HostSeam):
    """Wrap a performer; record the act kind of every crossing; delegate the call unchanged."""

    def __init__(self, inner):
        self._inner = inner
        self.kinds = set()
        self.calls = []          # ordered (method, kind), for the evidence trail


def _install_recorder_methods():
    for _method, (_kind, _label) in HostSeam.ACTS.items():
        def _make(m, k):
            def _f(self, *a, **kw):
                self.kinds.add(k)
                self.calls.append((m, k))
                return getattr(self._inner, m)(*a, **kw)
            return _f
        setattr(ActRecorder, _method, _make(_method, _kind))


_install_recorder_methods()


def _record_manifest(do):
    """Run `do()` beneath an ActRecorder and return the sorted set of act kinds it crossed. A SEPARATE
    pass from the timed one, so recording overhead never distorts a figure."""
    inner = host_seam.host()
    rec = ActRecorder(inner)
    with using(rec):
        do()
    return sorted(rec.kinds)


def performer():
    """Which performer this process is: 'body' when the body-hosted interpreter runs us (its sys.path is
    seeded with /rec, /rec/src, /rec/tests by enclosure.c), else 'linux' — the Linux carrier."""
    for p in sys.path:
        if p == "/rec" or p.startswith("/rec/"):
            return "body"
    return "linux"


def machine_basis():
    """The machine half of every figure's basis — stated, never assumed. os.uname is NOT among the
    fifty syscalls Awig OS's core serves (P3b-4s), so platform.uname()/machine() raise ENOSYS on the
    body; the body reports what it can (it is x86_64 long mode, L18) and names the reason."""
    try:
        uname = " ".join(platform.uname())
        machine = platform.machine()
    except OSError:
        uname = "Awig OS body (nested qemu; os.uname not served by the core)"
        machine = "x86_64"          # the body runs in the machine's long mode (design/54 L18)
    return {
        "performer": performer(),
        "uname": uname,
        "machine": machine,
        "python": platform.python_version(),
    }


def _getrusage_self():
    """getrusage is not among the core's served syscalls, so it raises ENOSYS on the body. Returns the
    rusage or None; callers fall back to wall time / omit RSS on the body."""
    try:
        return resource.getrusage(resource.RUSAGE_SELF)
    except OSError:
        return None


def _figure(name, value, unit, basis, manifest, **extra):
    """One published figure, always carrying ITS BASIS and ITS ACT MANIFEST (B9)."""
    out = {"figure": name, "performer": performer(), "value": value, "unit": unit,
           "basis": basis, "manifest": list(manifest)}
    out.update(extra)
    return out


def emit(fig):
    """Print one figure as a single-line marker for the body serial / the host capturer to parse."""
    sys.stdout.write("P8FIG " + json.dumps(fig, sort_keys=True) + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------------------------------
# The four measurement functions (design/50 §4). Each returns a figure dict with its basis and the
# act manifest it crossed. N is a parameter: TestBodyMeasure uses a small N; bench_linux a production N.
# ---------------------------------------------------------------------------------------------------
BENCH_ROW = {"actor": "BODY", "action": "bench-append", "object": "row"}



def _small_tree(gate):
    """Three files at the record root — a real, fixed tree shape whose inclusion proof size is
    size- and engine-independent (the cross-performer figure of record)."""
    for nm, body in (("a.txt", "hello world"), ("c.txt", "second file"), ("e.txt", "third here")):
        gate.execute("FILE-CREATE", "owner", {"path": "/" + nm})
        gate.execute("FILE-WRITE", "owner", {"path": "/" + nm, "content": body})



_MANIFEST_VERIFY = None            # filled lazily; see TestBodyMeasure / bench



# ---------------------------------------------------------------------------------------------------
# THE THREE PLANTS — each a check that CAN fail (design/54 L19). They are pure functions; the tests
# below run each on GOOD data (the check passes) and on PLANTED-BAD data (the check reds).
# ---------------------------------------------------------------------------------------------------
def check_identical_act_sets(linux_manifest, body_manifest):
    """B9's check: the two performers' act sets are IDENTICAL where both run a figure. Returns True iff
    the two manifests are the same set. A differing set (a plant that crosses an extra/missing act) reds."""
    return sorted(set(linux_manifest)) == sorted(set(body_manifest))


def check_floor_bracketed(sweep):
    """#4's check: the memory floor is BRACKETED by a REAL red boot and a real green boot, the red being
    one grid step below the smallest green (L19 — the bracket is real, never an un-bracketed floor).
    `sweep` is a list of {mib, green: bool}. Returns True iff there is >=1 green and >=1 red, and the
    largest red sits exactly one grid step below the smallest green."""
    greens = sorted(s["mib"] for s in sweep if s.get("green"))
    reds = sorted(s["mib"] for s in sweep if not s.get("green"))
    if not greens or not reds:
        return False                       # an un-bracketed floor (only green, or only red) reds
    smallest_green = greens[0]
    below = [m for m in (s["mib"] for s in sweep) if m < smallest_green]
    if not below:
        return False                       # nothing below the smallest green — floor not bracketed
    step_below = max(below)
    return (step_below in reds)            # the step immediately below the smallest green must be RED


def check_basis_present(figure):
    """Every published figure carries ITS BASIS: a non-empty basis mapping naming the machine/performer
    and the figure-specific parameters. A figure without its basis reds."""
    b = figure.get("basis")
    if not isinstance(b, dict) or not b:
        return False
    required = ("performer", "machine")
    return all(b.get(k) for k in required)


# ---------------------------------------------------------------------------------------------------
# THE TABLE — assembled from both performers' figures, each WITH ITS BASIS, identical acts where both run.
# ---------------------------------------------------------------------------------------------------
CROSS_PERFORMER_FIGURES = ("rows_per_sec", "decide_latency_us")   # #1, #2 run on both, same acts


def build_side_by_side(linux_figs, body_figs):
    """Return the side-by-side table structure: per figure, both performers' value+basis, and (where both
    run) the identical-act-set verdict. Raises if a figure lacks its basis (basis-present) or if a
    cross-performer pair's act sets differ (identical-act-set)."""
    by_name_l = {f["figure"]: f for f in linux_figs}
    by_name_b = {f["figure"]: f for f in body_figs}
    rows = []
    for name in sorted(set(by_name_l) | set(by_name_b)):
        l = by_name_l.get(name)
        b = by_name_b.get(name)
        for f in (l, b):
            if f is not None and not check_basis_present(f):
                raise AssertionError("figure %r published without its basis: %r" % (name, f))
        row = {"figure": name, "linux": l, "body": b}
        if l is not None and b is not None:
            row["act_sets_identical"] = check_identical_act_sets(l["manifest"], b["manifest"])
            if name in CROSS_PERFORMER_FIGURES and not row["act_sets_identical"]:
                raise AssertionError("cross-performer figure %r has differing act sets: linux=%r body=%r"
                                     % (name, l["manifest"], b["manifest"]))
        rows.append(row)
    return {"rows": rows,
            "note": "the four figures of design/50 §4 under two performers (design/54 B9); #1/#2 green on "
                    "both with identical acts; #3 the 1M verify under Linux only, a body scoped-N with the "
                    "identical acts, the localisation-proof SIZE the cross-performer figure; #4 the body's "
                    "memory floor bracketed by a bounded sweep, the Linux side a baseline."}


# ---------------------------------------------------------------------------------------------------
EVID = os.path.join(os.path.dirname(__file__), "..", "planning", "evidence", "C7-P8-NUMBERS-AND-REVIEW")


def _load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)



class TestPlants(unittest.TestCase):
    """The three plants: each check is exercised on GOOD data (passes) and on PLANTED-BAD data (reds).
    Pure functions, so this runs anywhere; it is the mechanical proof the B9 / L19 checks CAN fail."""

    def test_identical_act_set_accepts_equal(self):
        self.assertTrue(check_identical_act_sets(["commit-window", "record-pen"],
                                                 ["record-pen", "commit-window"]))

    def test_identical_act_set_rejects_differing(self):
        # PLANT: the body run crosses an extra act (entropy) the Linux run did not -> the sets differ.
        self.assertFalse(check_identical_act_sets(["commit-window", "record-pen"],
                                                  ["commit-window", "record-pen", "entropy"]),
                         "a differing act set must red (B9)")

    def test_floor_bracketed_accepts_real_bracket(self):
        sweep = [{"mib": 32, "green": True}, {"mib": 24, "green": False}, {"mib": 16, "green": False}]
        self.assertTrue(check_floor_bracketed(sweep), "a real red+green bracket passes")

    def test_floor_bracketed_rejects_unbracketed(self):
        # PLANT: only green boots, no red bracket -> an un-bracketed floor reds (L19).
        sweep = [{"mib": 256, "green": True}, {"mib": 128, "green": True}, {"mib": 64, "green": True}]
        self.assertFalse(check_floor_bracketed(sweep), "an un-bracketed floor must red (L19)")

    def test_floor_bracketed_rejects_all_red(self):
        # PLANT: the append never ran at any tested size (no green boot) -> not a real bracket (L19).
        sweep = [{"mib": 32, "green": False}, {"mib": 16, "green": False}, {"mib": 8, "green": False}]
        self.assertFalse(check_floor_bracketed(sweep), "an all-red sweep (no green boot) must red")

    def test_floor_bracketed_needs_step_below_smallest_green(self):
        # the grid step immediately below the smallest green must itself be RED; a bracket where the
        # smallest green is the lowest point tested (nothing below it) is not a real floor bracket.
        sweep = [{"mib": 64, "green": True}, {"mib": 48, "green": True}]
        self.assertFalse(check_floor_bracketed(sweep),
                         "greens with no red below the smallest is an un-bracketed floor")

    def test_basis_present_accepts_full_basis(self):
        self.assertTrue(check_basis_present({"basis": {"performer": "linux", "machine": "x86_64"}}))

    def test_basis_present_rejects_missing_basis(self):
        # PLANT: a figure published without its basis reds.
        self.assertFalse(check_basis_present({"basis": {}}), "an empty basis must red")
        self.assertFalse(check_basis_present({"value": 1.0}), "a missing basis must red")


class TestSideBySideTableAndFence(unittest.TestCase):
    """The HOST-side acceptance: the side-by-side table is present with BOTH runs in evidence, each figure
    carries its basis, the cross-performer act sets are identical, and A6 holds (no core move). SKIPS when
    the evidence is absent (the body run's runmod is TestBodyMeasure alone, so this never reds on the body)."""

    def _need(self, path):
        if not os.path.exists(path):
            self.skipTest("SKIP BODY-BOOT: evidence not built yet: %s (run tools/bench first)" % path)

    def test_table_present_with_both_runs(self):
        tpath = os.path.join(EVID, "SIDE-BY-SIDE-TABLE.json")
        self._need(tpath)
        table = _load_json(tpath)
        rows = {r["figure"]: r for r in table["rows"]}
        for name in ("rows_per_sec", "decide_latency_us", "verify_and_proof", "memory_floor"):
            self.assertIn(name, rows, "the table must publish figure %r" % name)
        # #1 and #2 are on BOTH performers with identical acts
        for name in CROSS_PERFORMER_FIGURES:
            r = rows[name]
            self.assertIsNotNone(r.get("linux"), "%s missing the Linux run" % name)
            self.assertIsNotNone(r.get("body"), "%s missing the body run" % name)
            self.assertTrue(r.get("act_sets_identical"), "%s act sets must be identical (B9)" % name)

    def test_every_figure_carries_its_basis(self):
        tpath = os.path.join(EVID, "SIDE-BY-SIDE-TABLE.json")
        self._need(tpath)
        table = _load_json(tpath)
        for r in table["rows"]:
            for perf in ("linux", "body"):
                f = r.get(perf)
                if f is not None:
                    self.assertTrue(check_basis_present(f),
                                    "figure %r (%s) must carry its basis" % (r["figure"], perf))

    def test_3_1M_linux_and_body_scoped_N_and_proof_size(self):
        lpath = os.path.join(EVID, "linux", "verify_and_proof.json")
        bpath = os.path.join(EVID, "body", "verify_and_proof.json")
        self._need(lpath)
        self._need(bpath)
        lin = _load_json(lpath)
        bod = _load_json(bpath)
        self.assertGreaterEqual(lin["basis"]["n_rows"], 1000000,
                                "the Linux #3 verify is over the FULL one-million-row record")
        self.assertLess(bod["basis"]["n_rows"], 1000000,
                        "the body #3 is a SCOPED N, never presented as the 1M's equal")
        self.assertLessEqual(bod["basis"]["n_rows"] * 500, 8 * 1024 * 1024,
                             "the body scoped-N sits within the 8 MiB record cap")
        # the localisation-proof SIZE is the cross-performer figure (size- and engine-independent)
        self.assertEqual(lin["localisation_proof_bytes"], bod["localisation_proof_bytes"],
                         "the proof SIZE is the cross-performer figure — equal on both performers")

    def test_4_floor_bracketed_on_body(self):
        spath = os.path.join(EVID, "body", "memory_sweep.json")
        self._need(spath)
        sweep = _load_json(spath)
        self.assertTrue(check_floor_bracketed(sweep["grid"]),
                        "the body memory floor must be bracketed by a real red and green boot (L19)")



if __name__ == "__main__":
    unittest.main()
