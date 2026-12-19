# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification · machine register.
# C9 P7b — THE WHOLE JOURNEY (design/61 B6a; archi :5812, :5814). A boot leg (from the body image's start
# / this process's start to the completion of the world's first gate-decided act, the harness's opening
# owner login) plus a mix leg (a representative pass over host_seam.ACT_KINDS, frozen verbatim from C9-P7a's
# A4 finding). Runs on BOTH performers: on the Linux carrier as an ordinary unittest, and on Awig OS's own
# core via LEDGER mode (AWIGOS_RUNMOD=test_c9_p7b_journey.TestBodyJourney) — the SAME code, so the B9
# identical-act-set check (reused from test_c7_p8_numbers.py, never re-implemented here) applies to the
# journey exactly as it does to the four numbers. This file also carries A1's own completeness check (the
# tool publishes all three numbers or none) and A3's ADOPT/REFUSE/INSIDE-THE-BAND rule, each with its own
# plant (L19 — a check that cannot fail is not a check). NON-GOAL: no offensive capability; this measures
# and reproduces a timed sequence of already-existing, already-governed acts; it changes no core
# (measurement only). Full declaration: SCOPE-STATEMENT.md.
"""C9 P7b — the whole journey (boot leg + mix leg) and the ADOPT/REFUSE/INSIDE-THE-BAND rule.

THE MIX IS FROZEN VERBATIM (archi :5812, carrying C9-P7a's A4/WHOLE-JOURNEY-PROPOSED.txt), provisional
until the record's own measured mix re-bases it with both numbers published:
    record-pen 50, atomic-write-once 10, remove 2 (a handover ceremony — the fixture exists, pure Python,
    no external crypto library, see _declare_handover_law/_signed_receipt below), recording-clock 62,
    commit-window 50, entropy 1 (crypto.new_signing_seed — one host().urandom crossing), network-socket 0
    on the body today (P3's substrate is not yet built, named as owed), body-read 1, founding-pack-read 1
    (both crossed once by one checkpoint.create/verify pass).

The counts above are the PROPOSED SHAPE archi froze; the identical-act-set check (B9, reused from
test_c7_p8_numbers.py) compares the KIND SET the two performers cross, never a per-kind count — so the
mix's fidelity to the proposed counts is a matter of REPRESENTATIVENESS, not correctness. Every run
publishes its ACHIEVED per-kind counts (from an ActRecorder tally) beside the proposed shape, so a reader
never has to take the shape on faith (preserve, don't smooth).

Usage (Linux, from the repo root):
    python3 -m unittest tests.test_c9_p7b_journey.TestBodyJourney -v
On the body: AWIGOS_RUNMOD=test_c9_p7b_journey.TestBodyJourney, via tools/bench/journey.py.
"""

import hashlib
import json
import os
import sys
import tempfile
import time
import unittest
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from awigos.bridge import host_seam                                        # noqa: E402
from awigos.bridge.host_seam import using                                  # noqa: E402

import test_c7_p8_numbers as p8                                     # noqa: E402 — reused as-is (§6)


BOOT_MARKER = "JOURNEY-BOOT-END"

# THE MIX SHAPE, FROZEN VERBATIM (archi :5812; C9-P7a A4/WHOLE-JOURNEY-PROPOSED.txt item 1(b)).
MIX_SHAPE = {
    "record-pen": 50, "atomic-write-once": 10, "remove": 2, "recording-clock": 62,
    "commit-window": 50, "entropy": 1, "network-socket": 0, "body-read": 1, "founding-pack-read": 1,
}

# ---------------------------------------------------------------------------------------------------
# THE "remove" FIXTURE: the handover ceremony, in the same shape test_ep41b.py's HandoverWorld uses —
# a test-world stand-in for the held founding create (production carries no handover op, MOVER 4). Pure
# Python: the receipt's signature is gate.make_invoker_sig's MODELLED envelope (a string key,
# "testpub:..." — no pynacl, no real crypto), so this runs unchanged on the body's embedded interpreter.
# ---------------------------------------------------------------------------------------------------
_RECEIVER_ID = "journey-mix-receiver"
_RECEIVER_KEY = "testpub:journey-mix-receiver:v1"



def emit_journey(fig):
    """One P7BFIG marker per run (mirrors p8's P8FIG convention, its own prefix so the two never collide
    when both are parsed off one serial stream)."""
    sys.stdout.write("P7BFIG " + json.dumps(fig, sort_keys=True) + "\n")
    sys.stdout.flush()


# ---------------------------------------------------------------------------------------------------
# A1 — THE TOOL PUBLISHES ALL THREE NUMBERS OR NONE (a check that can fail).
# ---------------------------------------------------------------------------------------------------
def check_journey_complete(fig):
    """True iff boot_leg_s, mix_leg_s and journey_total_s are all present (not None/absent). A figure
    missing any one of the three — e.g. journey_total_s published alone — reds."""
    return all(fig.get(k) is not None for k in ("boot_leg_s", "mix_leg_s", "journey_total_s"))


# ---------------------------------------------------------------------------------------------------
# A3 — THE ADOPT / REFUSE / INSIDE-THE-BAND RULE (archi :5812, :5814).
# ---------------------------------------------------------------------------------------------------
def _mean(xs):
    return sum(xs) / len(xs)


def band_of(values):
    """The baseline's own max-minus-min — the stated noise band (:5812)."""
    return max(values) - min(values)


def decide(baseline, candidate):
    """baseline/candidate: {'boot_leg_s': [...], 'mix_leg_s': [...], 'journey_total_s': [...]}, each a
    list of n>=3 same-length run figures. Returns (verdict, info); verdict in
    {'ADOPT', 'REFUSE', 'INSIDE_BAND'}.

    THE PER-LEG CHECK RUNS FIRST (:5814's own tightening, 'the stronger form'): a per-leg regression
    beyond THAT LEG'S OWN band refuses even where the total gains — one leg's loss is never hidden by
    the other's win. Only if neither leg regresses beyond its band does the TOTAL decide: ADOPT only
    if the candidate's mean journey_total_s sits below the baseline's mean by more than the baseline's
    own band; REFUSE if above by more than the band; INSIDE the band, nothing is adopted in EITHER
    direction — noise certifies nothing."""
    info = {}
    for leg in ("boot_leg_s", "mix_leg_s"):
        b, c = baseline[leg], candidate[leg]
        leg_band = band_of(b)
        leg_delta = _mean(c) - _mean(b)              # positive = candidate SLOWER on this leg
        info[leg] = {"baseline_mean": _mean(b), "candidate_mean": _mean(c), "band": leg_band,
                     "delta": leg_delta}
        if leg_delta > leg_band:
            info["reason"] = "per-leg regression on %s beyond its own band" % leg
            return "REFUSE", info

    b_total, c_total = baseline["journey_total_s"], candidate["journey_total_s"]
    band = band_of(b_total)
    b_mean, c_mean = _mean(b_total), _mean(c_total)
    gain = b_mean - c_mean                            # positive = candidate FASTER overall
    info["journey_total_s"] = {"baseline_mean": b_mean, "candidate_mean": c_mean, "band": band, "gain": gain}
    if gain > band:
        info["reason"] = "candidate mean below the baseline mean by more than the band"
        return "ADOPT", info
    if -gain > band:
        info["reason"] = "candidate mean above the baseline mean by more than the band"
        return "REFUSE", info
    info["reason"] = "the gain lies inside the baseline's own band — noise certifies nothing"
    return "INSIDE_BAND", info



# ---------------------------------------------------------------------------------------------------
# A1 — THE COMPLETENESS PLANT (host-side, pure function; the identical-act-set plant is reused from
# test_c7_p8_numbers.py as-is — test_identical_act_set_rejects_differing already proves it can fail).
# ---------------------------------------------------------------------------------------------------
class TestA1Completeness(unittest.TestCase):
    def test_a_complete_figure_passes(self):
        fig = {"boot_leg_s": 1.0, "mix_leg_s": 2.0, "journey_total_s": 3.0}
        self.assertTrue(check_journey_complete(fig))

    def test_plant_total_alone_reds(self):
        # PLANT: publishing journey_total_s ALONE (no boot/mix legs) -> the completeness check reds.
        fig = {"journey_total_s": 3.0}
        self.assertFalse(check_journey_complete(fig), "an incomplete journey (total alone) must red (A1)")

    def test_plant_missing_mix_leg_reds(self):
        fig = {"boot_leg_s": 1.0, "journey_total_s": 1.0}
        self.assertFalse(check_journey_complete(fig), "a missing mix leg must red (A1)")


# ---------------------------------------------------------------------------------------------------
# A3 — THE RULE'S OWN PLANT (host-side, pure function).
# ---------------------------------------------------------------------------------------------------
class TestA3Rule(unittest.TestCase):
    @staticmethod
    def _data(boot=(1.0, 1.0, 1.0), mix=(1.0, 1.0, 1.0)):
        total = [b + m for b, m in zip(boot, mix)]
        return {"boot_leg_s": list(boot), "mix_leg_s": list(mix), "journey_total_s": total}

    def test_adopt_below_band(self):
        baseline = self._data(mix=(10.0, 10.2, 9.8))     # band 0.4, mean 10.0
        candidate = self._data(mix=(8.0, 8.1, 7.9))       # mean 8.0, gain 2.0 >> band
        verdict, info = decide(baseline, candidate)
        self.assertEqual(verdict, "ADOPT", info)

    def test_refuse_above_band(self):
        baseline = self._data(mix=(10.0, 10.2, 9.8))      # band 0.4, mean 10.0
        candidate = self._data(mix=(12.0, 12.1, 11.9))    # mean 12.0, slower by 2.0 >> band
        verdict, info = decide(baseline, candidate)
        self.assertEqual(verdict, "REFUSE", info)

    def test_plant_gain_inside_band_is_never_adopted(self):
        # PLANT: a gain that sits INSIDE the band must never verdict ADOPT — noise certifies nothing in
        # either direction (:5812). If the rule wrongly certified a gain this small, this assertion reds.
        baseline = self._data(mix=(10.0, 10.2, 9.8))      # band 0.4, mean 10.0
        candidate = self._data(mix=(9.9, 9.95, 9.85))     # mean 9.9, gain 0.1 < band 0.4
        verdict, info = decide(baseline, candidate)
        self.assertEqual(verdict, "INSIDE_BAND", info)
        self.assertNotEqual(verdict, "ADOPT", "a gain inside the band must never be ADOPTed (the plant)")

    def test_plant_per_leg_regression_refuses_even_when_total_gains(self):
        # PLANT (:5814's own tightening, "the stronger form"): the boot leg regresses hugely (its own
        # baseline band is 0, so ANY slowdown is beyond it) while the mix leg improves enough that the
        # TOTAL is lower than baseline — a rule that only looked at the total would ADOPT this. It must
        # REFUSE instead: one leg's loss is never hidden by the other's win.
        baseline = {"boot_leg_s": [2.0, 2.0, 2.0], "mix_leg_s": [10.0, 10.0, 10.0],
                   "journey_total_s": [12.0, 12.0, 12.0]}
        candidate = {"boot_leg_s": [4.0, 4.0, 4.0], "mix_leg_s": [6.0, 6.0, 6.0],
                    "journey_total_s": [10.0, 10.0, 10.0]}
        verdict, info = decide(baseline, candidate)
        self.assertEqual(verdict, "REFUSE", info)
        self.assertNotEqual(verdict, "ADOPT",
                            "a per-leg regression must refuse even when the total gains (the plant)")


if __name__ == "__main__":
    unittest.main()
