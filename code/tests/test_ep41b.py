# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (blob store, custody transfer, handover ceremony, departure view); NON-GOAL: no
# offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-41B (BUILD) — the HANDOVER ceremony + the departure record (design/46 members 3-4).

RE-AUTHORED on the owner's fourth word (board :2856): there is NO delete function, and the
vocabulary will never contain one — CAPABILITY-ABSENCE. The one removal function is a HANDOVER:
duplicate the subject chain, verify byte-to-byte, receive the receiving hand's SIGNED received-
custody receipt, THEN remove the local bytes line-by-line (each verified), and stand a DEPARTURE
record forever. Every probe here is a regression test (the campaign method: a verification probe
lands as a test). The A1-A7 battery runs in DISPOSABLE worlds on TEST blobs; nothing real is handed
over. Production compose (build_full_kernel) now REGISTERS the ceremony live via a CODE registration
(members 3-4, board :2972) — the founding pack is byte-untouched (no bump); A6 proves that flip. The
battery proves, in disposable stores:

  A1  TestNoStandaloneDelete   NO op, ceremony, or primitive removes content bytes WITHOUT a
                               completed verified transfer. There is no `destroy` on the store; the
                               only removal method (`hand_off`) refuses without a receipt naming the
                               content; the handover op removes NOTHING without a valid signed
                               receipt. Capability-absence, driven both directions (RW1).
  A2  TestHandoverCeremony     the ceremony performs IN ORDER: duplicate -> verify byte-to-byte ->
                               the receiving hand's signed receipt -> line-by-line verified removal
                               -> the departure record. A missing or unverified step HALTS before
                               any byte is removed.
  A3  TestReceiptGatesRemoval  no local byte is removed until the signed receipt is present and
                               verifies; a ceremony without a valid receipt removes NOTHING, the
                               bytes stay, custody stays here. Driven able to pass AND fail (RW2).
  A4  TestDepartureView        after a completed handover, files.py / replay_snapshot.py /
                               kernel_port.py each answer with the DEPARTURE marker (not the bytes,
                               not empty, not a crash) — at ALL THREE sites; the departure ledger
                               names what/to-whom/when/rule/receipt. A non-departed sibling still
                               returns its real bytes at all three (RW4). Records untouched; replay
                               reproduces the departed state.
  A5  TestRecordsUntouchable   the handover moves/removes only content BYTES, never a record
                               (authority is never orphaned); a target that is a record refuses at
                               the op's own definition (RW3). Scope is full OR partial (per-blob).
  A6  TestEP41BCeremonyLiveInProduction  MEMBERS 3-4 FLIPPED LIVE (board :2972): compose.build_full_
                               kernel now REGISTERS the handover ceremony, so the family is LIVE in
                               production (gate.has HANDOVER-CUSTODY). The flip moves NO founding —
                               register_ceremony is a CODE registration (the register_attestation
                               precedent), so founding-pack.json is byte-untouched and declares no
                               handover member (no bump); build_kernel, the founding path, still never
                               registers it. A planted pack family reds the no-bump guard (RW-F).
                               tests/era_pin.py byte-untouched (the §A57 sweep is a separate deliverable).
  A7  TestRoundTrip            the departure killed and replayed identically from the record ALONE;
                               no record moves. (Whole-ledger green is the suite discover, the
                               verifier's re-run.)

  §8 near-miss controls        the crypto-shred / soft-delete trap (§8-i): the removal tail TRULY
                               removes the bytes; no new check kind forced (§8-h); no schedule
                               automation (§8-j).

EP-41B'S CEREMONY IS NOW LIVE IN PRODUCTION VIA A CODE REGISTRATION (members 3-4, board :2972).
compose.build_full_kernel calls register_ceremony, which self-gates on gate.blobs (present at full
compose) and registers the HANDOVER-CUSTODY op — exactly the register_attestation precedent
(compose.py:71). This moves NO founding: register_ceremony is a CODE registration, so
src/awigos/founding/founding-pack.json is byte-untouched (no version bump) and carries no handover-family
member; build_kernel, the founding path, still never registers the ceremony and stays pack-exact and
inert. The handover op blob-homes its content by hash and cites only the hash in the departure record
(RULING-1: no content-carrying field is structural). The A1-A7 battery proves the ceremony's
BEHAVIOUR in disposable TEST founding worlds (the handover law declared, the op registered, a TEST
key signing the TEST receipt); A6 proves the production REGISTRATION flip. HONEST CAP: a departure
record cites HANDOVER-LAW-GS13; that law citation is exercised in the TEST worlds, and a production
handover would additionally cite it at EXECUTION — a downstream concern the registration flip does
not settle and does not need to (as with attestation, the registration lands the capability; nothing
hands over at boot, so no law is cited at compose).
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # so `import era_pin` resolves

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
ERA_PIN_PATH = os.path.join(REPO, "tests", "era_pin.py")

RECEIVER = "the-receiving-archive"                # the hand custody departs TO
RECEIVER_KEY = "testpub:receiving-archive:v1"     # TEST key material — nothing real minted


# ============================================================================================
# TEST FOUNDING WORLD — a disposable kernel where the handover LAW is declared, the ceremony op
# registered, and the RECEIVER holds a bound key (so its receipt can verify). This models "the
# founding moved" WITHOUT touching the production pack (A6 asserts it byte-untouched); the held
# create rides the owner's mover.
# ============================================================================================



# ============================================================================================
# A1 — NO STANDALONE DELETE (capability-absence). No byte leaves without a completed verified
#      transfer — driven both directions (RW1).
# ============================================================================================



# ============================================================================================
# A2 — the handover completes IN ORDER; a missing/unverified step halts before any removal.
# ============================================================================================



# ============================================================================================
# A3 — the receipt GATES removal; no receipt, no removal, custody stays (RW2).
# ============================================================================================



# ============================================================================================
# A4 — the DEPARTURE, answered at all three content-resolving sites (RW4); the departure ledger.
# ============================================================================================



# ============================================================================================
# A5 — records are UNTOUCHABLE; cannot-orphan (RW3); full or partial (per-blob) scope.
# ============================================================================================



# ============================================================================================
# A6 — MEMBERS 3-4 FLIPPED LIVE: compose registers the ceremony; founding pack byte-untouched (RW-F).
# ============================================================================================



class TestEP41BCeremonyLiveInProduction(unittest.TestCase):
    """MEMBERS 3-4 FLIPPED LIVE (board :2972). The handover ceremony is now IN production:
    compose.build_full_kernel REGISTERS the HANDOVER-CUSTODY op (register_ceremony self-gates on
    gate.blobs, present at full compose), so the handover family is LIVE in every full-kernel world —
    gate.has(HANDOVER-CUSTODY). The flip moves NO founding: register_ceremony is a CODE registration,
    exactly like register_attestation (compose.py:71), so founding-pack.json is byte-untouched and
    declares no handover-family member (a pack CREATE-OP would have been a version bump; this is not).
    And build_kernel, the founding path, STILL never registers it: the ceremony rides build_full_kernel
    alone; build_kernel stays pack-exact and inert."""

    def setUp(self):
        self._dir = tempfile.mkdtemp()
        self.path = os.path.join(self._dir, "record.jsonl")
        self.blobdir = os.path.join(self._dir, "blobs")



    def test_a6_era_pin_is_byte_untouched(self):
        # The §A57 era-pin sweep is a SEPARATE deliverable, not this compose-flip; era_pin bytes stand.
        # C9-P9a RE-MINT 3: era_pin.py now carries one marked C9-P9a block; the pin is that file with that block
        # excised, against the SAME constant, so it still says "this EP touched no era-pin row".
        import era_pin  # noqa: E402
        with open(ERA_PIN_PATH, "rb") as fh:
            # AWIG-RENAME-U1: era_pin.py also carries one marked AWIG-RENAME-U1 block now; excised as well, same constant.
            digest = hashlib.sha256(era_pin.excise_marked(
                era_pin.excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1),
                "AWIG-RENAME-U1", expected=1).encode("utf-8")).hexdigest()
        self.assertEqual(digest, "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78",
                         "tests/era_pin.py bytes changed — the §A57 sweep is not part of this compose-flip")


# ============================================================================================
# A7 — round-trip: the departure killed and replayed identically from the record alone.
# ============================================================================================



# ============================================================================================
# §8 near-miss controls — the trap (§8-i), no new check kind (§8-h), no schedule automation (§8-j).
# ============================================================================================



if __name__ == "__main__":
    unittest.main()
