"""EP-25 — M2: files take authority (FUSE). THE CAMPAIGN CRUX.

The acceptance battery, named before the code (design/36 §8; the EP's own list).

  T-CUSTODY-IS-DERIVED   kill the derived tree, inode and fd state; replay the record
                         alone; the mount serves identical content and namespace. THE
                         CRUX DETECTOR — the one leg a passthrough-with-a-log fails.
  T-RECORD-UPSTREAM      the interrupted-crossing pair: append-then-crash heals to
                         effect; crash-before-append leaves nothing; no
                         effect-without-record path exists.
  T-UNMODIFIED-PROGRAM   cat / ls / cp / git cannot tell the mount from a native one.
  T-SHADOW-DIFF          empty under the workload battery.
  T-DIVERGENCE-HALT      a seeded divergence halts the assume and records the citation;
                         no false halts across the battery. BOTH directions.
  T-UID-IS-EVIDENCE      provenance carries the uid; actor resolution is a fold; no
                         identity table exists.
  T-COALESCE-CITED       a coalesced write event cites the recorded policy; with the
                         policy absent, no coalescing occurs (fail-closed).
  T-CUSTODY-MATRIX       (seed) in a DISPOSABLE zero-trust world: no account / no grant /
                         wrong space / covered, over open-write-unlink.
  T-ASOF-NATIVE          a directory answered as of a past T matches the replayed truth.
  T-RATE-GOVERNANCE      (custody scale) CACHE-only calls gain the store nothing;
                         DECISION and LAW rows each produce their covering record.
  T-FOLD-AT-RATE         (custody scale) the fold's inputs track governance, and a cached
                         answer is coherent-or-refuse.
  T-NO-STORED-TABLE      (custody scale) no permission table, no stored complement, no
                         identity table, on any path this EP adds.
  T-OPENNESS-UNTOUCHED   the founding openness grant is byte-intact.
  T-SEEDED-CITATIONS     every rule name this EP's ops and refusal paths cite resolves to
                         a record in the founding (ADDENDUM 4, the owner's containment line).
  T-PRESCRIPTIVE-IS-LAW  a permission-bearing attribute write records as LAW; every other
                         attribute write records as DECISION (ADDENDUM 3).

ADDENDUM 9's directed amend pass adds two, and its C4 judgement adds a third:

  T-LOCK-IS-RECORDED     a granted lock appends a rule-citing decision; a denied lock appends
                         a rule-citing refusal with the POSIX errno unchanged at the port.
                         Both directions, and the column proved able to fail (C1).
  T-UNLINK-READS-AS-UNLINK  the record of unlinking an open file shows the UNLINK decision,
                         with the port's rename-aside as mechanism beneath it; replay and the
                         POSIX contract both unchanged (C2).
  T-FIFO-IS-NOT-A-DEVICE a fifo is served and recorded (a name and a type; its data path is
                         the kernel's own pipe); a device node is refused with EPERM because
                         capability is EP-29's. The judgement C4 assigned to the builder,
                         written down as a test rather than as a sentence.

THE WORLD STAYS OPEN. Where a test narrows anything it does so inside a DISPOSABLE world
built for that test and thrown away with it; the live openness grant is never touched, and
T-OPENNESS-UNTOUCHED is what proves it.
"""

import errno
import json
import os
import shutil
import stat as statmod
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
# The FUSE adapter (fusepy over libfuse2) is staged in the lab, exactly as the campaign-1
# stepping-stone runner found it and as EP-21 stood it up. It stays OUTSIDE the zero-dependency
# core by the D9 precedent: the core is stdlib, the bridge adapter may bind libfuse. Its
# residence in a home directory rather than as a declared dependency is an honest cap and is
# raised with this EP — a test that depends on `~` is a test that can pass or vanish for
# reasons nothing in the repository states.
sys.path.insert(0, os.path.expanduser("~/gov-lab"))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve


REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "src")
MOTHER = "space:root"



# =============================================================================================
# T-CUSTODY-IS-DERIVED — the crux detector
# =============================================================================================



# =============================================================================================
# T-RECORD-UPSTREAM — the interrupted-crossing pair, exercised at the seam, both sides
# =============================================================================================



# =============================================================================================
# T-SHADOW-DIFF and T-DIVERGENCE-HALT — both failure directions
# =============================================================================================



# =============================================================================================
# T-UID-IS-EVIDENCE — the second named wrong reference, refused
# =============================================================================================



# =============================================================================================
# T-COALESCE-CITED — the calibration is visible, proposed, and cited; never silent
# =============================================================================================



# =============================================================================================
# T-ASOF-NATIVE — the ship-alone value of this stance
# =============================================================================================



# =============================================================================================
# T-RATE-GOVERNANCE (custody scale) — recording tracks governance, never operation
# =============================================================================================



def _policy_override(views, key, value):
    real = views.policy_value

    def fake(k, as_of=None):
        return value if k == key else real(k, as_of)
    return fake


# =============================================================================================
# T-FOLD-AT-RATE (custody scale) — the fold's inputs track governance; caches are coherent
# =============================================================================================



# =============================================================================================
# T-NO-STORED-TABLE (custody scale) — the structure guard over everything this EP adds
# =============================================================================================



# =============================================================================================
# T-CUSTODY-MATRIX (seed) — the four columns, proven able to fail, in a DISPOSABLE world
# =============================================================================================



# =============================================================================================
# ADDENDUM 3 — prescriptive content is LAW, whichever syscall carries it
# =============================================================================================



# =============================================================================================
# ADDENDUM 4 — every rule name this EP cites resolves to a record in the founding
# =============================================================================================



# =============================================================================================
# T-OPENNESS-UNTOUCHED — the grant is byte-intact (the EP-17 precedent)
# =============================================================================================



# =============================================================================================
# T-UNMODIFIED-PROGRAM — cat / ls / cp / git against a REAL kernel mount
# =============================================================================================

def _fuse_available():
    return os.path.exists("/dev/fuse") and (shutil.which("fusermount")
                                            or shutil.which("fusermount3"))



# =============================================================================================
# T-LOCK-IS-RECORDED (ADDENDUM 9 C1) — a lock is a governed act, and so is its refusal
# =============================================================================================



# =============================================================================================
# T-UNLINK-READS-AS-UNLINK (ADDENDUM 9 C2) — the decision, with the mechanism beneath it
# =============================================================================================



# =============================================================================================
# T-FIFO-IS-NOT-A-DEVICE (ADDENDUM 9 C4's withheld judgement, written down)
# =============================================================================================



# =============================================================================================
# ADDENDUM 10 — the last pass, DATA only. D1 landed; D2 could not, and the reason is a test.
# =============================================================================================



class TestStepLevelMarkingIsNotExpressible(unittest.TestCase):
    """T-STEP-MARKING-UNEXPRESSIBLE — the finding ADDENDUM 10 D2 ran into, asserted so it
    DIES the day the direction becomes executable.

    `design/10` §11.1e says "a row, OR A STEP within a row" is marked with its activating
    round and reported as not-run. Only the first half has a mechanism: `active` and
    `activates_at` are compiled at ROW level (`rows._compile_one`) and the runner drops an
    inactive row from the run. A step is a `{call, args}` pair that `probe.run_row` drives
    unconditionally, and `checks.check_abi` compares the observed step list against the
    pinned baseline positionally and then compares the whole final directory state.

    So there are exactly two row-data routes and both were MEASURED against the live mount
    rather than argued:

      declare it   a `marked` key on the step is accepted by the compiler and ignored by
                   the probe. The step still runs, still returns EPERM, and the row still
                   fails on the same two lines. A declaration that changes nothing is worse
                   than none, because it reads as scoping.
      drop it      removing the step shifts every later step out of line with the pinned
                   baseline ("step count 7 vs pinned 8", then three call-name mismatches)
                   and the pinned final state still names `dev.node`. Both stock baselines
                   would need re-capturing, and a capture rewrites the whole group's forty
                   pinned answers — a deliberate dated act under the pinning law, never a
                   consequence of editing one row.

    This test asserts the ABSENCE. When the harness gains step-level marking, both halves
    fail and the marking D2 directs becomes a row-data edit.
    """

    def _harness(self):
        sys.path.insert(0, REPO)
        from tools.conformance.harness import probe, rows as rows_mod
        return probe, rows_mod

    def test_a_marking_on_a_step_is_accepted_and_has_no_effect(self):
        probe, _rows_mod = self._harness()
        with tempfile.TemporaryDirectory() as d:
            row = {
                "row_id": "t-step-marking",
                "steps": [
                    {"call": "mkdir", "args": ["kept", "0o755"]},
                    {
                        "call": "mkdir",
                        "args": ["marked", "0o755"],
                        "marked": {"reason": "overlay-only namespace entry, out of C3 scope"},
                    },
                ],
            }
            obs = probe.run_row(row, d)
        self.assertEqual(len(obs["steps"]), 2, "the marked step was still driven")
        self.assertEqual(obs["steps"][1]["errno"], None)
        self.assertIn("marked", obs["state"], "the marked step still had its effect")
        self.assertNotIn(
            "marked", obs["steps"][1],
            "the observation carries no trace of the declaration either, so nothing "
            "downstream could act on it",
        )



def _is_mounted(path):
    try:
        with open("/proc/self/mountinfo") as f:
            return any(path in ln and "fuse" in ln for ln in f)
    except OSError:
        return False


if __name__ == "__main__":
    unittest.main()
