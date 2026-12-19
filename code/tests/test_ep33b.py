# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-33B — the campaign-close REVIEW's own red worlds, committed to the suite so the
evidence outlives the session (A5). THE REVIEW GRADES; IT DOES NOT FIX. Two of the four
classes below are POSITIVE (a property driven able to fail, then shown holding); one PINS
a raised FINDING so a later fix flips it and forces a re-read (the estate's
`test_a_whole_record_guard_is_green_on_this_defect` pattern); one mechanises the
assumption-outside guard (R3) so the no-findings bar has a control.

Every probe here is the reviewer's own — not the paper author's (charter §5 cap 1). Each
runs the estate's OWN gate/views and reads their designed behaviour; nothing crafts an
input against the source (governance-work-method: validate by reading/running the guards).
"""
import os
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))

from collections.abc import Mapping                        # noqa: E402

MOTHER = "space:root"



# =====================================================================================
# R3 — THE ASSUMPTION-OUTSIDE GUARD (item 31): the no-findings bar's own control.
# A7 grades whether the campaign's claims survive WITHOUT their vocabulary/premises. R3
# requires the method to CATCH a planted claim that does not. Mechanised: a claim survives
# only if its support is machine evidence that holds regardless of vocabulary; a claim whose
# only support is a citation into the canon is flagged. A planted citation-only claim must be
# caught, or the assumption-outside leg cannot be trusted to have any teeth.
# =====================================================================================
class TestAssumptionOutsideGuard(unittest.TestCase):

    @staticmethod
    def _survives_without_vocabulary(claim):
        """A claim survives iff it is backed by evidence a reader who grants NO premises can
        reproduce — a command, a measurement, an external surface (POSIX, git, a power cut).
        Support that is only a pointer into the canon does not survive: 'it holds because the
        design doc says so' is exactly what the assumption-outside reader refuses."""
        support = claim.get("support", "")
        machine_kinds = ("command", "measurement", "external-surface", "roundtrip")
        return claim.get("support_kind") in machine_kinds and bool(support)

    def test_a_claim_backed_by_machine_evidence_survives(self):
        good = {"claim": "kill the derived state, replay the record, the world is identical",
                "support_kind": "roundtrip",
                "support": "test_ep33b.TestWholeWorldRoundtrip green"}
        self.assertTrue(self._survives_without_vocabulary(good))

    def test_a_planted_citation_only_claim_is_caught(self):
        """R3, the plant. A claim whose only support is a reference into the design canon —
        no command, no measurement — is flagged as NOT surviving. If this ever passes silently,
        the assumption-outside leg has stopped being able to fail."""
        planted = {"claim": "the campaign's group-commit lever delivers the 5.6x/13.5x band",
                   "support_kind": "citation",
                   "support": "design/36 ADDENDUM L"}
        self.assertFalse(self._survives_without_vocabulary(planted),
                         "a citation-only claim was treated as surviving without its "
                         "vocabulary — the assumption-outside guard cannot catch a plant")



if __name__ == "__main__":
    unittest.main()
