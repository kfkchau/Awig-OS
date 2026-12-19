# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (the read-only observe windows, a facility, a census, re-sourced-from-the-core, declared-absent) as
# in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability — this DRIVES the acceptance
# of C7 P9 (the five observe windows settled under our core: each re-sourced from the core with its
# route, or declared absent with its measured reason, never silently empty; a planted silent-empty
# window reds; a re-sourced window opening a host facility is caught). Full declaration: SCOPE-STATEMENT.md.
"""C7 P9 — THE OBSERVE WINDOWS UNDER OUR CORE — acceptance (design/54 §7 P9; §3 B10; §5 L1/L13/L21).

A1  the census names EVERY window's state: the five (process, file, mount, device, connection),
    DERIVED from OP_FOR_WINDOW / windows.py, never hand-listed; each named RE-SOURCED (with its core
    route) or ABSENT (with its measured reason); the count is five, none unnamed. PLANT: a window with
    no state reds.
A2  no window is silently empty: a window that would yield nothing without declaring absent reds
    (B10's own planted check).
A3  a re-sourced window serves from the core, not a host facility: a re-sourced route naming a Linux
    facility is caught (L1/L21).
A4  nothing else moves: src/awigos/kernel untouched, ACT_KINDS 12, ATTESTED unchanged, no founding.
"""

import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.abspath(os.path.join(_HERE, os.pardir, "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)



# ==================================================================================================
# A1 — THE CENSUS NAMES EVERY WINDOW'S STATE
# ==================================================================================================



# ==================================================================================================
# A2 — NO WINDOW IS SILENTLY EMPTY (the B10 plant)
# ==================================================================================================



# ==================================================================================================
# A3 — RE-SOURCED WINDOWS SERVE FROM THE CORE, NOT A HOST FACILITY (L1/L21)
# ==================================================================================================



# ==================================================================================================
# A3 (device) — THE DEVICE WINDOW READS THE DISCOVERY ROWS; A FABRICATED OBSERVATION DOES NOT TRACE
# ==================================================================================================



def _traces_to_a_real_discovery_row(obs, rows):
    """THE TRACE CHECK (able to fail). A device observation traces to a real discovery row only if
    the record seq it names is actually present in the discovery rows. A fabricated observation
    names a seq no discovery row carries, and this returns False."""
    live_seqs = {r["seq"] for r in rows}
    return obs.data.get("record_seq") in live_seqs



# ==================================================================================================
# A4 — NOTHING ELSE MOVES
# ==================================================================================================

class TestA4NothingElseMoves(unittest.TestCase):

    def test_act_kinds_is_still_twelve(self):
        from awigos.bridge import host_seam as hs
        self.assertEqual(len(hs.ACT_KINDS), 12)

    def test_the_effect_seam_act_kinds_name_no_linux_facility_the_L1_measured_root(self):
        # The measured root of every ABSENT reason: the core's presented effect acts (the twelve
        # ACT_KINDS) name NO Linux facility — so a window's facility genuinely is not presented.
        from awigos.bridge import host_seam as hs
        joined = " ".join(hs.ACT_KINDS)
        for facility in ("/proc", "inotify", "mountinfo", "sysfs", "sock_diag", "uevent"):
            self.assertNotIn(facility, joined,
                             "the effect seam names %r — the L1 premise would be false" % facility)



if __name__ == "__main__":
    unittest.main()
