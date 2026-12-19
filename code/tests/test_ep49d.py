"""EP-49D — THE RECEIPT: ONE ROW, ONE RECEIPT, TWO BODIES (design/51 §3 N9, §4, §5, §9; D08.42, D08.48).

Named in planning/exec/EP-49D-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves the receiver's own
acknowledgement of a crossing:

  A1  a row received at body B produces EXACTLY ONE RECEIPT in B's record citing the row's content
      hash; a second receipt for the same row is refused (idempotent); a receipt whose content hash
      does not match the row it names binds nothing (RW-RECEIPT-NOT-BOUND).
  A2  B's receipt lands in B's OWN record; A's record is UNCHANGED by it; a cross-write (a foreign
      writer on a body's data dir) is refused by the single-writer lock — one pen per record (D08.30).
  A3  the receipt names the from-body as the sender's bound SYSTEM PUBLIC KEY + genesis hash (D08.42)
      and verifies the sender's SIGNATURE under that key (real-or-refused, N10); a copied seed shows
      as a FORK the chain exposes, never a silent clash; identity is what crossed (N4's cap).
  A4  one row crosses host->guest (two bodies); the second body appends ITS receipt to its OWN
      record; the two records' hashes are independent; the round trip verifies.
  A5  the content/chain hash a receipt cites EXCLUDES record_time (D08.40): two bodies recording one
      crossing at different times derive the SAME hash; a planted record_time inside the hashed
      content REDS.
  A6  the founding move mints RECEIPT as a data-born MINOR bump, attested in one entry; no check kind.

THE WRONG REFERENCE REFUSED BY NAME (design/51 §5, §9): the API gateway with auth middleware — a
token minted ABOVE the system as identity, the request treated as the act, a trust store BESIDE the
record. Here the receipt is the receiver's OWN row; the from-body is what CROSSED (a bound key +
genesis hash), never trust in the peer's own record; a second body's receipt never writes the
first's record (one pen per record). Validity is read FROM the record, not from a token store.

Every acceptance carries its RED WORLD, driven THROUGH the instrument (a control that cannot red is
the defect, §A42/§A64). The signing library is an OPTIONAL EXTRA: the from-signature verification
branches to its REFUSAL arm when absent (N10: real-or-refused, never faked) and its real arm when
present — the test_ep49a/b present/absent idiom.

THE HOST<->GUEST ARM (A4). The two bodies are two INDEPENDENT records (two data dirs, each with its
own single-writer lock). On the host both bodies are modelled as separate stores, exactly as EP-48
modelled the wire before EP-48G made it real (design/51 §5); the STRUCTURAL property — two records,
independent hashes, one pen per body, the round trip — is proven here and is what this class runs.
The physical guest-real arm (a real socket between this box and its own VM under the pinned kernel,
6.8.0-134-generic) runs IN-GUEST by EP-00 rule 9 and is filed as evidence; a RECEIPT is a governed
op, not kernel work, so the property is identical on either body.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# A fixed seed for a sender body's system key (its NAME, D08.42) and a different one — the check
# that can fail (a real signature under a different key does not verify).
SENDER_SEED = bytes(range(1, 33))
OTHER_SEED = bytes([9]) * 32

# A crossing — a row an outside entity submitted; its content hash is the crossing id (border.content_id).
A_ROW = {"action": "BORDER-SUBMIT", "object": "peer", "target": None,
         "payload": {"kind": "border-submit", "want": "read /x"}}



# =============================================================================================
# A1 — T-ONE-ROW-ONE-RECEIPT (+ RW-DOUBLE-RECEIPT / RW-RECEIPT-NOT-BOUND)
# =============================================================================================



# =============================================================================================
# A2 — T-ONE-PEN-HOLDS (+ RW-CROSS-WRITE) — the single-writer lock, one writer per data dir
# =============================================================================================



# =============================================================================================
# A3 — T-PEER-IDENTITY-EXPRESSIBLE (+ RW-WRONG-KEY / RW-COPIED-SEED-CLASH)
# =============================================================================================



# =============================================================================================
# A4 — T-HOST-GUEST-RECEIPT (+ RW-SAME-RECORD) — two bodies, two records
# =============================================================================================



# =============================================================================================
# A5 — T-CHAIN-HASH-EXCLUDES-RECORD-TIME (+ RW-RECORD-TIME-IN-CONTENT)
# =============================================================================================



# =============================================================================================
# A6 — T-RECEIPT-BUMP-ATTESTED (+ RW-NO-MOVE / RW-MAJOR) — the founding move (data-born MINOR)
# =============================================================================================

def _pack_records():
    import json
    repo = os.path.join(os.path.dirname(__file__), "..")
    with open(os.path.join(repo, "src", "awigos", "founding", "founding-pack.json"), "rb") as fh:
        return [r for step in json.loads(fh.read())["steps"] for r in step["records"]]


class TestReceiptBumpAttested(unittest.TestCase):
    def test_the_founding_is_at_or_beyond_the_EP49D_era_and_the_bump_is_attested(self):
        """A6: the founding rose one MINOR (1.42.0 -> 1.43.0, the base driven at dispatch) and the
        move is attested in ONE BUILD-PROGRESS entry (version + pack sha256). ERA-PINNED from birth
        (§A57, the manager's test_ep48 model): the version is a FLOOR at the EP-49D era, so a later
        founding mover advances the constitution WITHOUT touching this line. The load-bearing assertion
        is that THIS founding on disk is attested — audit() reads the live version and checks the log."""
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 43, 0),
                                "the founding is at or beyond the EP-49D era (1.43.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names both the version "
                        "and the pack sha256 (the required ledger duty, :1178/:2805)")



# =============================================================================================
# classmap — RECEIPT classified DECISION; a peer-sent row as INPUT (design/51 §4, N9)
# =============================================================================================



if __name__ == "__main__":
    unittest.main()
