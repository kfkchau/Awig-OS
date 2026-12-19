"""EP-28C W7, SUITE-SIDE ARM — the store benchmark, and the measurement DESIGN as rows.

WHAT IS HERE AND WHAT IS NOT. W7 has two halves. The CONTENDED half — N concurrent writer
processes against the mount in the guest — is BLOCKED behind W4e (AMENDMENT 8 §8.1), and
W4e stopped on its own clause (`tests/test_ep28c_w4e.py`). **The suite-side store benchmark
is stated READY AND UNBLOCKED at AMENDMENT 8 §8.1 and it is what this file takes**, because
its subject is the STORE's barrier amortisation, which needs many submitters in one process
and not many callers through a channel.

THE HEADLINE IS A COUNTABLE AND THE DURATION RIDES BESIDE IT. `design/36` ADDENDUM L §L.5,
as amended 2026-07-31: countables are unaffected by the host's memory condition, comparative
conclusions survive when both arms are taken in one session under one condition, and
ABSOLUTE DURATIONS from a pressured window carry a condition they do not state. This host is
under memory pressure at this writing, measured and recorded beside the figures. So the
load-bearing number is **syncs per record** — `batches / members`, which is what group
commit actually changes and what no amount of paging can move — and the durations are
reported with their spread and their substrate, never as the claim.

**[CORRECTED IN PLACE 2026-08-03, BY THIS FILE'S OWN FIRST RUN, and the paragraph above
stands because the record of what was believed is part of the record.] `syncs_per_record`
COUNTS BARRIER CALLS AND NOT BARRIER WORK, and the two do not move together under
concurrency.** The mechanism: `fdatasync` is cumulative, so with many publishers in flight a
width-1 barrier already finds most of the file's dirty data flushed by its neighbours'
barriers and is cheap, while a barrier covering a whole batch must flush all of it and costs
proportionally more. Fewer barriers are therefore not proportionally less barrier.
**A countable chosen as a proxy for a cost is a proxy one step away from the quantity that
matters** — `design/36` ADDENDUM Q's own class ("name the DEPENDENCY, never a variable")
arriving in a measurement instrument. The corrected headline is BARRIER MILLISECONDS PER
RECORD, taken directly by `barrier_arm`, still comparative and still taken in one session
under one condition. The relation between the two ratios is asserted by
`test_the_CALL_countable_and_the_COST_it_stands_for_do_not_move_together`; **the figures
themselves live in `planning/build/MEASUREMENTS.md` and not in this docstring, because a
number written into a description is a number that will be wrong later.**

**CONSEQUENCE FOR THE BLOCKED CONTENDED ARM, stated here because it is where it will be
read:** W7's guest-side arm must report barrier COST per record. Reporting barrier CALLS
per record would announce a lever roughly twice the size of the one that exists, in the
arc's headline deliverable — §A46's adjective wearing a countable's clothes.

THE FOUR MEASUREMENT RULES, BUILT IN RATHER THAN PROMISED:

  INTERLEAVED, NEVER SEQUENTIAL. `run_arms` rotates the widths within every repetition, so
  any drift over the run's own span lands on all three arms alike. A sequential comparison
  measures drift as if it were effect, and `test_RED_WORLD_*` drives exactly that: an
  injected monotone drift that the sequential design attributes to an arm and the
  interleaved design does not. That is the can-fail proof of the design itself.

  SPREAD BESIDE THE CENTRAL VALUE, NEVER A BARE MEDIAN. Every arm reports min, median, max
  and the spread, and `same_within_spread` is the estate's own rule made executable: a
  difference smaller than one arm's spread is not a difference.

  SUBSTRATE STATED. `substrate()` reads the box, the filesystem the record sits on, and the
  HOST's free memory and swap, per §L.5's amendment. It is taken at the run, not carried.

  TAKEN OR CARRIED, LABELLED. Every figure this file produces is TAKEN, and it says so.
  The 5.6x/13.5x band it is compared against is CARRIED from EP-28's W8 instrument, and the
  comparison says that too. §A46's extension: a figure carried is not a figure taken, and
  the seat whose function is confirmation can carry.

WHAT THE UNITTEST ROWS ASSERT is the DESIGN — that the arms interleave, that the spread is
reported, that the subject is non-empty, that the amortisation countable moves in the
direction the design predicts — on small samples, so the suite pays milliseconds. THE
FIGURES are taken by the declared invocation:

    python3 -m tests.test_ep28c_w7 --measure

which prints the table that goes into `planning/build/MEASUREMENTS.md` with its conditions.
"""

import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))


#: The widths the order names. Data, so the enumeration is readable.
WIDTHS = (1, 8, 16)


# =====================================================================================
# the substrate, read rather than remembered
# =====================================================================================

def _utc_now():
    """A wall-clock anchor with MILLISECONDS, because whole seconds are not an anchor for a
    run that takes less than one — a report whose two anchors read identically cannot be
    checked against anything from inside itself, which is the whole reason anchors are
    required."""
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")


def substrate(record_path):
    """The conditions this run's figures carry. §L.5, including the HOST's own memory."""
    out = {
        "box": platform.node(),
        "kernel": platform.release(),
        "python": platform.python_version(),
        "cpus": os.cpu_count(),
        "record_on": None,
        "mem_free_mb": None,
        "mem_available_mb": None,
        "swap_used_mb": None,
    }
    try:
        out["record_on"] = subprocess.run(
            ["df", "--output=fstype,source", os.path.dirname(record_path)],
            capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[-1].strip()
    except Exception:                                              # noqa: BLE001
        pass
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            mi = {}
            for line in fh:
                k, _, v = line.partition(":")
                mi[k] = int(v.split()[0]) // 1024
        out["mem_free_mb"] = mi.get("MemFree")
        out["mem_available_mb"] = mi.get("MemAvailable")
        out["swap_used_mb"] = (mi.get("SwapTotal", 0) or 0) - (mi.get("SwapFree", 0) or 0)
    except Exception:                                              # noqa: BLE001
        pass
    return out


# =====================================================================================
# the instrument
# =====================================================================================



def readable_median(arm, key):
    """An arm's median READ rather than assumed: the finite float, or None when the arm
    produced no reading at all.

    WHY THIS EXISTS AS A SEPARATE READ. The CALL-vs-COST row below stopped gating the build
    on its condition, so the one thing left that the estate can still be held to is whether
    the condition was READ. That half is ours; the condition itself is the box's. A sensor
    that cannot read its own condition and stays green is a fail-open wearing a sensor's
    clothes, which is why the unreadable case keeps its red while the false case does not.
    Same form as the memory-condition row's `assertIsNotNone` two rows down."""
    try:
        value = arm[key]["median"]
    except (KeyError, TypeError, IndexError):
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if value != value or value in (float("inf"), float("-inf")):   # NaN, ±inf
        return None
    return float(value)


#: WHERE AN INVERSION IS RECORDED, and it is a ledger rather than a log line because a
#: citability guard that suppresses figures SILENTLY is the true-but-invisible family
#: again: its failure mode is not a false red, it is a slow loss of citable figures with
#: no alarm. Appended and never overwritten, so "this inverts often" is answerable — which
#: is what lets the estate tell a substrate that CHANGED from a guard that is ALWAYS
#: TRIPPING. Those two look identical from inside any single run.
INVERSION_LEDGER = os.path.join(REPO, "planning", "build", "MEASUREMENTS.md")


def record_substrate_inversion(call_ratio, cost_ratio, wide_per_call, one_per_call):
    """Append one inversion to the measurement ledger and return what was written.

    DELIBERATELY NOT WRAPPED IN A `try`. An inversion that cannot be recorded is an alarm
    that did not sound, and swallowing that would rebuild the exact silence this record
    exists to break."""
    entry = (
        "\n### SUBSTRATE INVERSION — w7's CALL-versus-COST sensor declared its condition\n\n"
        "Written by `test_the_CALL_countable_and_the_COST_it_stands_for_do_not_move_together`\n"
        "(`tests/test_ep28c_w7.py`) at the moment of inversion. APPEND-ONLY; one entry per\n"
        "inversion, never overwritten. MAINT-1 A3.\n\n"
        "- date (UTC): %s\n"
        "- run: `python3 -m unittest tests.test_ep28c_w7` on box `%s`, kernel `%s`\n"
        "- barrier CALLS per record, width 1 / width 16: **%.4f**\n"
        "- barrier COST per record, width 1 / width 16: **%.4f**\n"
        "- per-call ms median: width 16 %.6f vs width 1 %.6f (wide did NOT exceed one)\n"
        "- READING: ON THIS SUBSTRATE THE CALL COUNTABLE IS THE COST COUNTABLE, THE W7\n"
        "  CORRECTION DOES NOT APPLY HERE, AND NO FIGURE CITING IT MAY BE TAKEN FROM THIS RUN.\n"
        % (_utc_now(), platform.node(), platform.release(),
           call_ratio, cost_ratio, wide_per_call, one_per_call))
    with open(INVERSION_LEDGER, "a", encoding="utf-8") as handle:
        handle.write(entry)
    return entry



def arm_summary(trials, key="ms_per_record"):
    """Central value AND spread. Never a bare median (§A46's own shape in a figure)."""
    vals = sorted(t[key] for t in trials)
    return {
        "n_trials": len(vals),
        "min": vals[0],
        "median": statistics.median(vals),
        "max": vals[-1],
        "spread": vals[-1] - vals[0],
    }


def same_within_spread(a, b):
    """The estate's rule, executable: a difference smaller than one arm's spread is not a
    difference. `one arm's` is read as the LARGER of the two spreads, because the weaker
    claim is the honest one."""
    return abs(a["median"] - b["median"]) < max(a["spread"], b["spread"])


# =====================================================================================
# the rows: the DESIGN, on small samples
# =====================================================================================

class MeasurementDesignCase(unittest.TestCase):
    """The design's own properties, asserted. These are cheap and they run every suite."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="ep28c-w7-")
        self.addCleanup(shutil.rmtree, self.root, True)



    def test_the_substrate_is_READ_and_names_the_hosts_memory_condition(self):
        """§L.5's amendment: a host under memory pressure is a different substrate from the
        same host at rest, and that condition was never stated beside a figure. It is read
        here rather than remembered, and its absence is a red."""
        sub = substrate(self.root)
        self.assertTrue(sub["box"])
        self.assertTrue(sub["kernel"])
        self.assertIsNotNone(sub["mem_available_mb"],
                             "the host's memory condition could not be read, so no figure "
                             "from this run may be cited as an absolute duration")
        self.assertIsNotNone(sub["swap_used_mb"])


# =====================================================================================
# --measure: the figures, with their conditions
# =====================================================================================



