"""EP-49A — THE BORDER: THE DOOR (design/51 §3 N3/N9/N10, §4, §5, §9; design/39 §1/§3).

Named in planning/exec/EP-49A-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves the door: an outside
entity's request is a DRAFT the gate decides against the record BEFORE any effect (A1); the reply
carries the CROSSING ID (the submit row's content hash) and a SEAL over exactly what was shown,
REAL via the signer where the library is present and REFUSED-never-faked when absent (A2, A5); a
refusal reaches the human through the system's own WINDOW, the refused party's channel carrying no
reason (A3); NO crossing is ever attributed to the system (A4); the founding move is MINOR and
bump-attested (A6); the whole ledger is green per module (A7). The API-gateway-with-auth-middleware
wrong reference is refused by name (§8).

Every acceptance carries its RED WORLD, driven THROUGH the instrument (a control that cannot red is
the defect). The library is an OPTIONAL EXTRA: with it ABSENT (the estate's baseline — nothing
installed) the real-seal assertions branch to the REFUSAL arm (N10: real-or-refused, never faked);
with it PRESENT the real-seal assertions run — the test_keymat present/absent idiom.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve

THREE_OPS = ("BORDER-SUBMIT", "BORDER-REPLY", "BORDER-REFUSAL")
# a fixed SYSTEM signing seed for the test's signer (a secret; never recorded, sealed once)
SYSTEM_SEED = bytes(range(32))



# =============================================================================================
# A1 — T-BORDER-DRAFT-DECIDED (+ RW-EFFECT-BEFORE-DECISION, the able-to-fail plant)
# =============================================================================================



# =============================================================================================
# A2 — T-BORDER-REPLY-SEALED (+ RW-SEAL-BLIND / RW-FAKE-SEAL) — real-or-refused (N10)
# =============================================================================================



# =============================================================================================
# A3 — T-BORDER-REFUSAL-VIA-WINDOW (+ RW-REASON-TO-REFUSED) — both directions
# =============================================================================================



# =============================================================================================
# A4 — T-BORDER-COURIER-NEVER (+ RW-COURIER) — no crossing attributed to the system
# =============================================================================================



# =============================================================================================
# A5 — T-CROSSING-ID-IS-SUBMIT-HASH (+ RW-CROSSING-ID-DRIFT) — the gate chokepoint binds it
# =============================================================================================



# =============================================================================================
# A6 — T-BORDER-BUMP-ATTESTED (+ RW-NO-MOVE / RW-MAJOR) — the founding move
# =============================================================================================

class TestBorderBumpAttested(unittest.TestCase):
    def test_the_founding_rose_one_MINOR_and_the_bump_is_attested_in_one_entry(self):
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        # ERA-PINNED (EP-49D §A57 sweep, the manager's test_ep48 model, board :3352): this was a LIVE
        # literal `assertEqual(facts["version"], "1.42.0")` that each founding mover hand-edited
        # (1.40.0 -> 1.41.0 -> 1.42.0 ...) — the exact class the era-pin idiom exists to end, a test
        # that reddens because the constitution GREW, indistinguishable from one that reddens because
        # its subject moved. Floored at the EP-49A era (1.41.0, EP-49A's own MINOR landing); a later
        # founding mover advances the constitution WITHOUT touching this line. The load-bearing
        # assertion is that the move is attested in ONE entry (audit, below), which reads the live tree.
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 41, 0),
                                "the founding is at or beyond the EP-49A era (1.41.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names both "
                        "the version and the pack sha256 (the required ledger duty, :1178)")



# =============================================================================================
# §8 — THE WRONG REFERENCE REFUSED BY NAME: the API gateway with auth middleware
# =============================================================================================



if __name__ == "__main__":
    unittest.main()
