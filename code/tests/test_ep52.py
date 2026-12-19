"""EP-52 — FIREWALL-IN-THE-RECORD: the firewall as rules IN the record, the enforcement seam named.

Named in planning/exec/EP-52-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves design/51 N8: a
FILTER-DECISION is a recorded, rule-citing DECISION over the socket table (EP-48); the firewall
rule is a CREATE-RULE of law class NET-LAW-FILTER IN the record (not a table beside it); 'which
rule decided' is a FOLD (subsystems/filter.py); routing/name split policy (FILTER-DECISION) from
INPUT (ANSWER-RETURNED, the world's fact); the enforcement seam to the guest kernel's netfilter is
NAMED (guest-netfilter) and the host record never claims the drop; per-packet traffic is never a
record; the founding move is MINOR and bump-attested.

The GUEST-REAL end-to-end drop (one FILTER-DECISION -> one netfilter rule installed in the guest ->
a real refusal readable from the record) is driven GUEST-ONLY by planning/evidence/EP-52/guest-seam.sh
under the pinned kernel (EP-00 rule 9); its captured output rides the close. This module is
record-level and appends no kernel act on the host (RW-HOST-KERNEL).

Every acceptance carries its RED WORLD (§4), produced THROUGH the instrument (§A42): a control
that cannot red is the defect (§A64).
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve

REPO = os.path.join(os.path.dirname(__file__), "..")
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")


def _pack_records():
    with open(PACK_PATH, "rb") as fh:
        return [r for step in json.loads(fh.read())["steps"] for r in step["records"]]



# =============================================================================================
# A1 — T-FILTER-DECISION-RECORDED (+ RW, the able-to-fail plant)
# =============================================================================================



# =============================================================================================
# A2 — T-FILTER-RULE-IS-LAW (+ RW-TABLE-BESIDE, load-bearing through the instrument)
# =============================================================================================



# =============================================================================================
# A3 — T-ENFORCEMENT-SEAM-NAMED (record-level; the guest-real drop rides guest-seam.sh) + RW
# =============================================================================================



# =============================================================================================
# A4 — T-ROUTING-POLICY-VS-INPUT (policy=FILTER-DECISION, world-fact=INPUT) + RW-ROUTING-AS-DECISION
# =============================================================================================



# =============================================================================================
# A5 — T-NO-PACKET-ROWS (a census under load: zero per-packet rows) + RW-PACKET-ROW
# =============================================================================================



# =============================================================================================
# A6 — T-EXTENDED-LEDGER (both directions: too-weak recorded, too-wedged still admitted)
# =============================================================================================



# =============================================================================================
# A7 — T-FOUNDING-BUMP (MINOR; version + pack sha in one entry; census driven +1) + RW-MAJOR
# =============================================================================================

class TestFoundingBump(unittest.TestCase):
    def test_the_founding_version_is_at_or_beyond_the_EP52_era_and_the_bump_is_attested(self):
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        # ERA-PINNED (the era-pin idiom, EP-48 A7 precedent): floored at the EP-52 era (1.46.0, when
        # this test was written); a later founding mover advances the constitution WITHOUT touching
        # this line. The load-bearing assertion is that the move is ATTESTED in ONE entry.
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 46, 0),
                                "the founding is at or beyond the EP-52 era (1.46.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names both the "
                        "version and the pack sha256 (the required ledger duty, :1178)")

    def test_the_op_population_is_ninety_three_driven_not_carried(self):
        # THE §A57 CENSUS: a new OP moves the op-population by +1 from its live value at dispatch.
        # EP-50 (VIEW-SERVICE) moved it 91 -> 92; EP-52 (FILTER-DECISION) moves 92 -> 93. The count
        # the test_ep30 pins (:189 len(drove), :256 len(set(drove))) enumerate — moved BY NAME here.
        recs = _pack_records()
        op_defs = [r for r in recs if (r.get("payload") or {}).get("kind") == "op_definition"
                   and r["payload"].get("name")]
        # C6a VT-2 (CREATE-RELATIONSHIP MINTED live, MINOR 1.51.0 -> 1.52.0) moved 93 -> 94 BY NAME (§A57).
        self.assertEqual(len(op_defs), 99)                            # the op-population census (C8-VIEW-SUBMIT +1; C8-P7 +1; C8-P8 +1); C9-P5a 97 -> 98 (+INSTALL-PRESS); C9-P5b 98 -> 99 (+INSTALL-WRITE)
        self.assertEqual(len({r["payload"]["name"] for r in op_defs}), 99)   # distinct, no double; C9-P5a 97 -> 98 (+INSTALL-PRESS); C9-P5b 98 -> 99 (+INSTALL-WRITE)
        self.assertIn("FILTER-DECISION", {r["payload"]["name"] for r in op_defs})



if __name__ == "__main__":
    unittest.main()
