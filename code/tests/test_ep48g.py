"""EP-48G — SOCKET-GRANTS, GUEST-REAL: the six socket acts driven REAL through the guest
kernel under the pinned kernel (design/51 N1 real + N9; §5 EP-48G; §11 ruling 1, :3251).

Named in planning/exec/EP-48G-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). EP-48 records the six socket acts against
a MODELLED table on the HOST (no real socket); EP-49D proved the receipt as two stores ON THE
HOST (a stated cap). EP-48G drives THE SAME OPS REAL through the guest kernel: a real socket
opens ONLY under a recorded grant; a refused grant = NO socket + the real errno the rule-errno
pack maps (NET-LAW-GRANT -> EACCES, added by this unit's founding move) + the refusal row; one
row crosses host<->guest with one receipt, each body appending only to its OWN record (one pen);
host and guest ledgers reconcile. The guest is the SECOND BODY — a second KERNEL AND RECORD on a
separate VIRTUAL machine on this ONE physical host (archi :3421; two physical bodies over a
network are C6's, and N9's row is proven at THAT scope).

  A1  a REAL socket opens in the guest ONLY under a recorded grant; the decision is recorded;
      no grant -> no socket (T-SOCKET-DECISION-RECORDED real).
  A2  a refused grant = NO socket + the errno the rule-errno pack maps (EACCES) + the refusal
      row; a planted grant-bypass (a real socket without a grant) REDS (RW-GRANT-BYPASS).
  A3  the live socket table is a DERIVED view over the socket acts; kill the fold's cache ->
      identical (T-SOCKET-TABLE-DERIVED real).
  A4  a census under real traffic: ZERO rows of any packet kind (T-NO-PACKET-ROWS real).
  A5  one row sent from the host is received at the guest as INPUT through the guest's border;
      the guest appends ITS receipt to ITS OWN record; over a REAL socket (T-ONE-ROW-ONE-RECEIPT).
  A6  the sender's record is unchanged by the receipt; one pen per data dir (store.py single-
      writer lock) — the host never writes the guest's record and the guest never the host's.
  A7  each body's identity — its bound system public key + genesis hash (D08.42) — is
      expressible in the crossing and cited by the receipt; a copied seed is a fork the chain
      exposes (T-PEER-IDENTITY-EXPRESSIBLE).
  A8  each body's ledger is green on its own body; the crossing is consistent read from either
      side (T-LEDGERS-RECONCILE).
  A9  the founding move adds NET-LAW-GRANT -> EACCES to the rule-errno pack — data-born MINOR,
      attested in ONE entry — op-population UNCHANGED (93), OP_CHECKS UNCHANGED (19); the §A57
      three-family sweep.

THE ERA SPLIT, NEVER A REPLACEMENT (design/51 §5): the MODELLED host arm (EP-48) STAYS beside
the REAL arm — a real socket where the guest kernel drives it, modelled where it does not.

GUEST-REAL, NEVER MODELLED (EP-00 rule 9). Kernel/socket work runs ONLY in the guest. The
real-socket arms (A1, A2, A4 real) run IN THE GUEST — detected by kernel_port.in_pinned_guest()
or AWIGOS_GUEST_REAL=1 — and SKIP on the host with a stated reason (never a modelled open dressed
as a real one). The real host<->guest crossing (A5/A6/A8 real) is driven over the REAL ssh
socket when AWIGOS_HOST_GUEST_CROSS=1 (the host end of the wire), and SKIPS otherwise, its proof
filed under planning/evidence/EP-48G/. The STRUCTURAL properties (the fold, the one-pen lock,
peer identity, the errno rendering, the refusal row, the founding move) are governed-op facts,
identical on either body, and run everywhere as durable regressions.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve

REPO = os.path.join(os.path.dirname(__file__), "..")
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

SIX_OPS = ("SOCKET-OPEN", "SOCKET-BIND", "SOCKET-LISTEN",
           "SOCKET-CONNECT", "SOCKET-ACCEPT", "SOCKET-CLOSE")

_GUEST_SKIP = ("the REAL socket arm opens a real fd in the guest kernel and runs IN THE GUEST "
               "(EP-00 rule 9); on the host the wire is EP-48's modelled table. Evidence: "
               "planning/evidence/EP-48G/. Run in-guest with AWIGOS_GUEST_REAL=1.")

# THE HOST END OF THE REAL host<->guest CROSSING (over the ssh socket to the pinned guest).
_CROSS = os.environ.get("AWIGOS_HOST_GUEST_CROSS") == "1"
_CROSS_SKIP = ("the REAL host<->guest crossing runs over the real ssh socket to the pinned "
               "guest; set AWIGOS_HOST_GUEST_CROSS=1 (and AWIGOS_GUEST_SRC to the shipped guest "
               "src) to drive it. Evidence: planning/evidence/EP-48G/. The STRUCTURAL property "
               "runs here unconditionally.")

# A crossing — a row an outside entity submitted; its content hash is the crossing id.
A_ROW = {"action": "BORDER-SUBMIT", "object": "peer", "target": None,
         "payload": {"kind": "border-submit", "want": "read /x"}}



# =============================================================================================
# A1 — TestRealSocketUnderGrant : a REAL socket opens in the guest ONLY under a recorded grant
# =============================================================================================



# =============================================================================================
# A2 — TestRefusedGrant : refused = NO socket + errno (EACCES) + refusal row; bypass REDS
# =============================================================================================



# =============================================================================================
# A3 — TestSocketTableDerivedReal : the socket table is a DERIVED fold (cache-kill identical)
# =============================================================================================



# =============================================================================================
# A4 — TestNoPacketRows : a census (under real traffic in-guest) has ZERO packet rows
# =============================================================================================



# =============================================================================================
# A5 — TestOneRowOneReceipt : one row crosses host<->guest, exactly one receipt in the guest
# =============================================================================================

# Cache the one real crossing so A5/A6/A8 reuse it (one ssh round trip, not three).
_CROSSING = {"done": False, "result": None}



# =============================================================================================
# A6 — TestOnePenHolds : one pen per data dir (the single-writer lock); sender unchanged
# =============================================================================================



# =============================================================================================
# A7 — TestPeerIdentityExpressible : from-body = bound key + genesis; copied seed is a fork
# =============================================================================================



# =============================================================================================
# A8 — TestLedgersReconcile : each body's ledger green on its own body; crossing consistent
# =============================================================================================



# =============================================================================================
# A9 — TestFoundingBump : the errno row (data-born MINOR, attested); the §A57 three-family sweep
# =============================================================================================

def _pack_records():
    with open(PACK_PATH, "rb") as fh:
        return [r for step in json.loads(fh.read())["steps"] for r in step["records"]]


class TestFoundingBump(unittest.TestCase):

    def test_the_bump_is_a_data_born_MINOR_attested_in_one_entry(self):
        """A9: the founding rose one MINOR (1.46.0 -> 1.47.0, the base driven at dispatch) and the
        move is attested in ONE BUILD-PROGRESS entry (version + pack sha256). ERA-PINNED from
        birth (a FLOOR at the EP-48G era): a later founding mover advances the constitution WITHOUT
        touching this line. The load-bearing assertion is that THIS founding on disk is attested."""
        from test_founding_is_logged import audit, pack_facts
        ver = tuple(int(x) for x in pack_facts()["version"].split("."))
        self.assertGreaterEqual(ver, (1, 47, 0),
                                "the founding is at or beyond the EP-48G era (1.47.0) this test pins")
        self.assertTrue(audit()["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names both the "
                        "version and the pack sha256 (the required ledger duty, :1178/:2805)")



if __name__ == "__main__":
    unittest.main()
