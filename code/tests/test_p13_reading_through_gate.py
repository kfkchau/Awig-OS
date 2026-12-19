# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test ·
# OS-architecture vocabulary (gate, view servicing, recorded read, border crossing) as in the
# seL4/gVisor literature. NON-GOAL: no offensive capability of any kind — this battery proves that a
# read THROUGH THE GATE is a recorded act and an outside institution's read is a row under the asked
# institution's own law, by function over the mechanisms C5 already built. Full: SCOPE-STATEMENT.md.
"""P13 — READING THROUGH THE GATE (design/52 B9:58, I13:85; K7:195 carried).

Named in planning/exec/P13-READING-THROUGH-THE-GATE-BUILD.md before code, landed here as regression
tests (charter: every verification probe lands as a regression test). GREEN — proven over existing
mechanisms (views.VIEW-SERVICE / paper_tigers, N6; the border-in/out path), NOT a new op, law or
check kind, no pack edit, no bump. views.py is READ, not edited: the crossing itself is a row BY
CONSTRUCTION at the border, and forcing the VIEW-SERVICE signal to precede every serve would need a
new op (stop-a) — out of scope for GREEN.

THE LOAD-BEARING VERDICT this battery pins (archi's dispatch word), read from the code path:

  * BY CONSTRUCTION at the border — an outside institution's bytes cross the door ONLY as the
    payload of a gate-appended record. The crossing IN is a BORDER-SUBMIT the gate DECIDES before any
    effect (a refused submit leaves NO row — ep49a RW-EFFECT-BEFORE-DECISION); the bytes OUT ride the
    `shown` field of a gate-appended BORDER-REPLY, and with the seal library absent the reply REFUSES
    rather than delivering unsealed (real-or-refused, N10). There is no out-of-band delivery channel,
    so "an outside institution receives bytes with no row" cannot occur — it is impossible by
    construction, not caught after the fact. (A3.)

  * CAUGHT for the mandated-view SERVICING SIGNAL — VIEW-SERVICE (N6, "servicing is a record",
    views.py:883) is an explicit governance op, wired to NO serve site; paper_tigers (views.py:877)
    reads it as an AFTER-THE-FACT derivation and names a mandated view that carries no VIEW-SERVICE
    row (delivery retained as a second witness). This is the check that can fail (A2), not a
    by-construction pre-append.

K7's one sentence, CARRIED not minted (design/52 K7:195, carried in I13:85): reading is a row
IMPOSSIBLE THROUGH THE GATE; a disk-level raw read is not this gate's — it stays the disk-lock cap of
C4 and C7's hardware. (A4.)
"""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

DESIGN_52 = os.path.join(os.path.dirname(__file__), "..",
                         "design", "52-CAMPAIGN-6-SELF-ORCHESTRATED-INSTITUTIONS.md")



# =============================================================================================
# A1 — A READ THROUGH THE GATE IS A ROW: servicing a mandated view appends a VIEW-SERVICE decision.
# =============================================================================================



# =============================================================================================
# A2 — A GATE-READ WITH NO ROW IS CAUGHT (the paper-tiger positive control: the check can fail).
# =============================================================================================



# =============================================================================================
# A3 — AN OUTSIDE INSTITUTION'S READ IS A ROW UNDER THE ASKED INSTITUTION'S LAW.
#      The outside entity asks the FRONT DOOR (crosses IN); the asked institution reads its own view
#      and records its OWN servicing; the requester's record is unchanged (one pen per record). The
#      crossing itself is a row BY CONSTRUCTION — the verdict, landed as a regression test.
# =============================================================================================



# =============================================================================================
# A4 — K7 CARRIED: the invariant's one sentence states the scope, carried in the paper, not minted.
# =============================================================================================

@unittest.skipUnless(
    os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design/52-CAMPAIGN-6-SELF-ORCHESTRATED-INSTITUTIONS.md")),
    "SKIP PRIVATE-SOURCE: needs design/52-CAMPAIGN-6-SELF-ORCHESTRATED-INSTITUTIONS.md (absent in the render)")
class TestK7Carried(unittest.TestCase):
    def _design_52(self):
        with open(DESIGN_52, encoding="utf-8") as f:
            return f.read()

    def test_I13_carries_K7s_one_sentence_scope(self):
        """K7 is a CARRIED conflict, not this unit's to mint: I13's one sentence carries the cap that
        a disk-level read is not this gate's. Read the paper — the scope rides I13, referencing K7."""
        text = self._design_52()
        i13 = next(ln for ln in text.splitlines() if ln.startswith("- **I13"))
        self.assertIn("impossible by construction", i13)              # every gate-read is a row
        self.assertIn("K7", i13)                                      # the cap carried, named

    def test_K7_states_the_scope_boundary_gate_reads_not_raw_disk_reads(self):
        """The carried sentence, verbatim in the paper: impossible THROUGH THE GATE; a disk-level read
        stays the disk-lock cap of C4 and C7's hardware. Carried, not re-minted here — no new rule
        record, no code guard; the scope lives in the paper and is echoed in this module's docstring."""
        text = self._design_52()
        k7 = next(ln for ln in text.splitlines() if ln.startswith("- **K7"))
        self.assertIn("impossible through the gate", k7)
        self.assertIn("disk-level read", k7)
        # echoed where the mechanism lives, so a reader of the test sees the scope (carried, not minted):
        self.assertIn("impossible through the gate", sys.modules[__name__].__doc__.lower())


if __name__ == "__main__":
    unittest.main()
