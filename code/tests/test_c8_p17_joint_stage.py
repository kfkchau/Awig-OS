# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture
# vocabulary (a stage holding's SOURCE — self-declared or GRANTED under a received rule; the
# handshake's redundancy admission under one common parent-signed grant). NON-GOAL: no offensive
# capability of any kind — this records the DERIVED case archi ruled at :4894 (redundancy under one
# received rule hash is admitted, never a stored declaration) by function. Full declaration:
# SCOPE-STATEMENT.md.
"""C8 P17 — A STAGE HELD JOINTLY UNDER ONE GRANT (plan planning/exec/
C8-P17-JOINT-STAGE-UNDER-ONE-GRANT.md, re-mint sha256 17e6eee9…; ruling archi :4894, countersign
:4904/:5601, re-mint ruling :5598).

Before this unit: a stage granted by a parent and adopted by the child was in the active
constitution but was NOT a `held_stages` holding (the gap :4894 names); two machines presenting the
SAME (stage, scope) were refused I8 whatever the source of their holdings. After: a holding has a
SOURCE (self-declared, `grant_hash` None; or GRANTED under an adopted received rule, `grant_hash` =
that rule's content hash); the handshake admits a shared (stage, scope) as redundancy iff the
RECEIVER's own holding is granted (read from ITS OWN adoption record, never presented) and the
COUNTERPART's presented grant VERIFIES against the parent key the RECEIVER itself holds in its own
live relation — never a read of the counterpart's record (I1).

  A1  A GRANTED HOLDING IS A HOLDING. held_stages() lists a received+adopted held_stage rule with its
      grant_hash; a self-declared row lists with grant_hash None.
  A2  REDUNDANCY UNDER ONE GRANT IS ADMITTED. two machines each holding the SAME received grant are
      not a double-claim at the handshake.
  A3  EVERY OTHER SHARED HOLDING STAYS REFUSED I8 — five named cases.
  A4  THE RECEIVER'S SIDE COMES FROM ITS OWN RECORD, never anything presented.
  A5  SEPARATION OF POWERS AND EXISTING HANDSHAKES UNCHANGED — a granted holding counts toward I16
      like any holding; refuse_double_claim's self-claim behaviour byte-identical (A5's other half —
      whole existing suites test_p6_live_stages / test_p11_handshake / test_p10_auto_receive /
      test_c8_p12_marker_census green, unchanged — is proven by running them, not re-proven here).
  A6  THE FOUNDING MOVES BY EXACTLY THIS — I8's text in step 24, plus the bump, nothing else.

Every acceptance carries its RED WORLD (L19, able-to-fail), driven through the instrument.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

PARENT_KEY = "ed25519-pub:p17-parent"
ATTACKER_KEY = "ed25519-pub:p17-attacker"
OTHER_PARENT_KEY = "ed25519-pub:p17-other-parent"


# ---- shared fixtures (the test_p6_live_stages / test_p10_auto_receive idiom, reused) -------------



# =================================================================================================
# A1 — A GRANTED HOLDING IS A HOLDING
# =================================================================================================



# =================================================================================================
# A2 — REDUNDANCY UNDER ONE GRANT IS ADMITTED
# =================================================================================================



# =================================================================================================
# A3 — EVERY OTHER SHARED HOLDING STAYS REFUSED I8
# =================================================================================================



# =================================================================================================
# A4 — THE RECEIVER'S SIDE COMES FROM ITS OWN RECORD
# =================================================================================================



# =================================================================================================
# A5 — SEPARATION OF POWERS AND EXISTING HANDSHAKES UNCHANGED
# =================================================================================================



# =================================================================================================
# A6 — THE FOUNDING MOVES BY EXACTLY THIS
# =================================================================================================

class TestFoundingMovesByExactlyThis(unittest.TestCase):
    def test_i8_text_carries_the_redundancy_case_and_the_pack_moved_to_1_78_0(self):
        import json
        with open(PACK_PATH, encoding="utf-8") as f:
            pack = json.load(f)
        self.assertEqual(pack["founding_version"], "1.85.0")  # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)
        step = next(s for s in pack["steps"] if s["step"] == "24-unfounded-cites-founded")
        self.assertEqual(len(step["records"]), 2)
        i8 = next(r for r in step["records"] if r["payload"]["rule_id"] == "I8")
        self.assertIn("UNLESS BOTH HOLD IT UNDER THE SAME RECEIVED RULE", i8["payload"]["text"])
        self.assertIn("Disjoint scopes, or a single holder, pass.", i8["payload"]["text"])
        # nothing else on the row moved
        self.assertEqual(i8["payload"]["scope"], "space:root")
        self.assertEqual(i8["payload"]["enforcement"], "live")
        self.assertEqual(i8["rule_cited"], "BOOT-INT")

    def test_PLANT_a_two_case_text_disagrees_with_the_runtime_admission(self):
        """PLANT (able-to-fail): the exact defect C8-STALE-PLAN-AUDIT-2026-09-28 named — a founded row
        whose TEXT still reads the pre-P17 two-case law disagrees with a gate that ADMITS the
        redundancy case. A hand-held OLD text fails a check the LANDED text passes."""
        old_two_case_text = (
            "ONE MACHINE PER STAGE PER SCOPE: A SECOND MACHINE CLAIMING A STAGE ANOTHER ALREADY HOLDS "
            "FOR THE SAME SCOPE MUST BE REFUSED at the handshake, naming every conflicting stage and "
            "scope. Disjoint scopes, or a single holder, pass. A world founded without this row keeps "
            "citing I8 as that era did, a name with no row.")

        def _text_admits_redundancy(text):
            return "UNLESS BOTH HOLD IT UNDER THE SAME RECEIVED RULE" in text

        import json
        with open(PACK_PATH, encoding="utf-8") as f:
            pack = json.load(f)
        step = next(s for s in pack["steps"] if s["step"] == "24-unfounded-cites-founded")
        i8 = next(r for r in step["records"] if r["payload"]["rule_id"] == "I8")
        real_text = i8["payload"]["text"]

        self.assertTrue(_text_admits_redundancy(real_text), "the LANDED text must state the case")
        self.assertFalse(_text_admits_redundancy(old_two_case_text),
                         "the plant must be able to fail: the OLD text disagrees with the admission")

    def test_pack_diff_is_i8s_text_and_the_bump_only(self):
        """Read from a command: the whole-pack git diff touches exactly two lines (the bump and I8's
        text) — evidence: planning/evidence/C8-P17-JOINT-STAGE-UNDER-ONE-GRANT/A0-genesis-seq-diff.txt
        (the genesis-seq-preserving replay) is the mechanical form of this claim; this regression pins
        the pack's OWN shape so a future edit that grows step 24 by a row is caught here too."""
        import json
        with open(PACK_PATH, encoding="utf-8") as f:
            pack = json.load(f)
        step = next(s for s in pack["steps"] if s["step"] == "24-unfounded-cites-founded")
        self.assertEqual(len(step["records"]), 2)
        by_id = {r["payload"]["rule_id"]: r for r in step["records"]}
        self.assertEqual(set(by_id), {"AR-2", "I8"})


if __name__ == "__main__":
    unittest.main()
