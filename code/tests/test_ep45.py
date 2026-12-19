# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (Merkle root, cross-attestation, mutual receipt, recovery capacity, subtree localization);
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-45 (BUILD) acceptance + red-world battery: cross-attested checkpoints under the recovery-capacity law.

design/47 §4 (the diving-buddy — two witnesses, mutual receipt, no shared write-path) + design/37 §5
(the recovery-capacity law — content × relational redundancy; Merkle-shaped cross-attest, damage
localizes). A CROSS-ATTESTED CHECKPOINT is EP-44's checkpoint made MERKLE-SHAPED: its provenance
carries a Merkle root over its tree-state, so a verification mismatch LOCALIZES to the diverging subtree
instead of reddening the whole; two checkpoints taken by INDEPENDENT folds cross-reference each other's
roots and the pairing verdict is a MUTUAL RECEIPT. Every probe here is a regression test (the campaign
method). The battery runs in DISPOSABLE test founding worlds; nothing real is checkpointed by it. The
recovery-capacity law create — HELD when this battery was built — has since LANDED in production
founding (EP-FND-CAPACITY-LAW, MINOR 1.36.0 -> 1.37.0), so A6/A7 assert the live state.

  A1  TestMerkleRootCarried       provenance carries a Merkle root over the tree-state (leaf =
                                  canonical_hash of a file node; a directory = canonical_hash over [the
                                  dir's OWN metadata entry, its children's sorted (name,hash) pairs] under
                                  scheme 2 — B11, EP-MAINT-OUTSIDE-2; children-only survives as scheme 1,
                                  keyed by the scheme a checkpoint records; root = the top). Persisted and
                                  read back, byte-identical (rides EP-44 A1).
  A2  TestDamageLocalizes         a recomputed tree differing in ONE subtree localizes to that subtree;
                                  an unchanged sibling's hash matches and is reported clean (RW1: a bare
                                  "tree mismatch" that names nothing is EP-44's verify, not this one).
  A3  TestMutualReceipt           two checkpoints by INDEPENDENT folds, each carrying the OTHER's root;
                                  the pairing holds only when BOTH confirm (RW2: a one-sided pairing).
  A4  TestNoSharedWritePath       the two roots must arise from INDEPENDENT folds; a pairing tracing to
                                  ONE writer is refused (RW3). COMPUTATION-blindness, one machine.
  A5  TestVerifiableWithoutEngine the root and the pairing receipt verify against the record + blobs
                                  ALONE — no gate/views/engine, reusing the reader, never a second fold
                                  (RW4, the air rider :2963).
  A6  TestCapacityLawCreate       the recovery-capacity law create is admitted in a TEST founding world;
                                  production founding-pack.json now CARRIES the law (LANDED,
                                  EP-FND-CAPACITY-LAW) (RW6: a truncating recover-capacity wording).
  A7  TestCoverageStated          a per-subsystem coverage declaration (population + basis); a bare
                                  "recoverable" is REFUSED by the founding door (RW5, §A51).
  TestRedWorlds                   RW1-RW6 driven THROUGH the instrument, named (§A42).

Honest cap (design/47 §4, the :3044 precision): A4 proves COMPUTATION-blindness within ONE machine
(the design/28 §7 shape) — the two folds are independent computations, neither reading the other. The
two-PHYSICAL-bodies half of the diving buddy (one witness in the chip's own memory, one on disk, no
shared write-path across devices) is C7's and is NOT claimed here.
"""

import inspect
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")


# ---- test-world record-plane helpers (the EP-41B/EP-44 stand-in for the files ops) ---------------

def _mkdir(store, path):
    store._append({"actor": "owner", "action": "FILE-MKDIR", "object": path,
                   "rule_cited": "ROOT-NEG-5", "payload": {"path": path}})


def _write_file(store, blobs, path, content):
    h = blobs.put(content)
    store._append({"actor": "owner", "action": "FILE-CREATE", "object": path,
                   "rule_cited": "ROOT-NEG-5",
                   "payload": {"path": path, "node_type": "file", "perm": "644"}})
    store._append({"actor": "owner", "action": "FILE-WRITE", "object": path,
                   "rule_cited": "ROOT-NEG-5",
                   "payload": {"path": path, "content_hash": h, "length": len(content)}})
    return h



# ---- the recovery-capacity law record, built in the test (the LANDED founding create's stand-in) --
#
# The create LANDED at EP-FND-CAPACITY-LAW (MINOR 1.36.0 -> 1.37.0): production founding-pack.json now
# carries RECOVERY-CAPACITY-1 in the production convention shape (PC_RUNTIME / non-root). This stand-in
# keeps the TEST-WORLD envelope (SYSTEM / root:True) so the founding door's root-scope referential
# check engages for the RW near-misses (a ghost scope is refused) — but its TEXT is READ from the
# production row, so the law has ONE wording estate-wide and cannot become a stored copy.



# ==================================================================================================
# A1 — THE MERKLE ROOT PINNED AND CARRIED
# ==================================================================================================



# ==================================================================================================
# A2 — DAMAGE LOCALIZES
# ==================================================================================================



# ==================================================================================================
# A3 — THE MUTUAL RECEIPT (the diving-buddy pairing)
# ==================================================================================================



# ==================================================================================================
# A4 — NO SHARED WRITE-PATH (the common-mode red)
# ==================================================================================================



# ==================================================================================================
# A5 — VERIFIABLE WITHOUT THE ENGINE (the air rider)
# ==================================================================================================



# ==================================================================================================
# A6 — THE RECOVERY-CAPACITY LAW ADMITTED (LANDED in production, EP-FND-CAPACITY-LAW)
# ==================================================================================================

class TestCapacityLawCreate(unittest.TestCase):



    def test_a6_the_production_founding_carries_the_recovery_capacity_law(self):
        # the create LANDED (EP-FND-CAPACITY-LAW, MINOR 1.36.0 -> 1.37.0): production
        # founding-pack.json now CARRIES the recovery-capacity law as a data-born row in the
        # production convention shape (PC_RUNTIME / non-root / scope space:root), so the held
        # assertions INVERT to live — RECOVERY-CAPACITY and its recover_discipline are present.
        with open(PACK_PATH, encoding="utf-8") as fh:
            real = fh.read()
        self.assertIn("RECOVERY-CAPACITY", real)
        self.assertIn("recover_discipline", real)


    def test_a6_rw_f_the_carries_check_can_fail_a_stripped_copy_reds_it(self):
        # §A64 — a check that cannot fail is not a check. Production carries the law; strip its id from
        # a COPY of the pack text and the carries-assertion WOULD red (the guard is real), while
        # production stays byte-untouched. The inverse of the old plant-into-copy proof.
        with open(PACK_PATH, encoding="utf-8") as fh:
            real = fh.read()
        self.assertIn("RECOVERY-CAPACITY", real)                  # production carries it (the live state)
        stripped = real.replace("RECOVERY-CAPACITY", "SOME-OTHER-RULE-ID")
        self.assertNotIn("RECOVERY-CAPACITY", stripped)           # remove it and the assertIn fails


# ==================================================================================================
# A7 — §A51 COVERAGE STATED, NOT ASSUMED
# ==================================================================================================



# ==================================================================================================
# RED WORLDS — RW1-RW6 driven THROUGH the instrument, named (§A42)
# ==================================================================================================



if __name__ == "__main__":
    unittest.main()
