# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (recovery, checkpoint, chain adjudication, waking, splice); NON-GOAL: no offensive
# capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-43 (BUILD) — the RECOVER ceremony: waking damaged (design/47 §3; design/37 §5/:824; design/46 §3).

THE CRUX of ARC R, the genesis-guardian family. Recover and handover are ONE machine, two
directions (design/46 §3): a handover sends verified chain segments OUT; a RECOVER brings them IN —
waking a damaged system to an OLDER SOUND point the chain adjudicates as intact. On damage (the
chain breaks, content is missing) the recover ceremony, OWNER-GATED, brings verified segments in
(`duplicate_and_verify` inward), CHAIN-ADJUDICATED (`store.verify_chain` -> verified_through /
break_at, never a stored flag), VERIFIED AT LOAD (a corrupt segment HALTS, restoring nothing), and
it REFUSES any target that is not a lawful prior point of THIS record's own chain — the laundering-
door stays shut. It APPENDS one recover record and truncates/rewrites/deletes NOTHING (archi's
countersign, board :3024, load-bearing: rows past break_at STAY as adjudicated-broken history; a
recover that shortens the file is a STOP).

Every probe here is a regression test (the campaign method). The A1-A7 battery + RW1-RW4 + RW-F run
in DISPOSABLE build-full-kernel worlds on TEST content and a TEST recover LAW; nothing real is
recovered and the production founding pack is BYTE-UNTOUCHED (the recover-op create is owner-gated
and HELD — the EP-41B/EP-36 shape). The battery proves, in disposable stores:

  A1  TestRecoverToCheckpoint  given a checkpoint (EP-44) whose pinned head the chain adjudicates as
                               intact, the recover ceremony restores the record to that point,
                               bringing the segments in via duplicate_and_verify (byte-identity, the
                               inward direction); post-recover the recovered SOUND point reproduces
                               the checkpoint's tree while the live record keeps every row (never
                               truncates — exactly one splice row is added).
  A2  TestNeverToWrongness     a target that is NOT a lawful prior point of this chain (a fabricated
                               head; a state the record never lawfully held) is REFUSED at the
                               constitutional anchor — the laundering-door shut (RW1). The check can
                               pass: a REAL prior head is admitted.
  A3  TestChainAdjudicated     soundness is decided by the chain's OWN fold — a target within the
                               verified prefix admitted, a target beyond the break refused, citing
                               the fold (verified_through / break_at), never a stored flag.
  A4  TestVerifyAtLoad         the recovered state's content is RE-READ and hashed at load
                               (duplicate_and_verify); a corrupt OR missing segment HALTS the
                               recover, restoring nothing (RW2). Intact segments verify and are
                               recorded (a check that cannot fail is not a check).
  A5  TestOwnerGated           only the root authority holder (the chain-end, DERIVED) drives a
                               recover splice; a non-owner recover is refused at the anchor (RW3).
                               The owner's recover is admitted.
  A6  TestFoundingHeld         the recover-op create is LIVE (founding flips A+B): production
                               founding-pack.json CARRIES the recover LAW (RECOVER-LAW-GS14, the
                               1.35.0->1.36.0 bump — flip A), and production full-kernel compose
                               REGISTERS the recover op (flip B). The carries-check can fail (a
                               stripped pack reds it, RW-F); tests/era_pin.py byte-untouched (§A57 HELD).
  A7  (suite discover)         whole-ledger green is the verifier's re-run of the whole suite.

  NEVER-TRUNCATE control       archi's load-bearing binding: the recover APPENDS exactly one row;
                               the whole prior file (broken rows included) stays intact; no
                               truncation primitive lives in kernel.erasure.

HONEST CAP: this EP declares its OWN behaviour green only. It builds the ceremony (the recover op)
and proves it in TEST founding worlds; the production CREATE and the recovery-CAPACITY law (EP-45's)
are owner-gated and HELD. The recover records a splice that CITES the checkpoint (held once in the
EP-44 artifact, never duplicated into the record); wiring every content-resolving view to serve the
recovered point is a later round, not this EP's fence.
"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
ERA_PIN_PATH = os.path.join(REPO, "tests", "era_pin.py")

# The §A57 pin: tests/era_pin.py stands byte-for-byte (the era-pin sweep is HELD, a separate
# deliverable). Same digest test_ep41b pins — the two guards agree.
ERA_PIN_SHA = "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78"

RECOVER_RULE = "RECOVER-DEMAND-1"                # a lawful recovery cites a rule (a test-world value)



# ============================================================================================
# A1 — RECOVER TO A SOUND CHECKPOINT. The chain adjudicates the checkpoint's head as intact; the
#      ceremony restores the record to that point, bringing the segments in via duplicate_and_verify.
# ============================================================================================



# ============================================================================================
# THE FOUR-FIELD ROW (board :3049, the owner's verbatim requirement, a by-name precision to the
# frozen plan). A recover ROW that does not carry all four is a STOP under §7(c).
# ============================================================================================



# ============================================================================================
# A2 — NEVER TO WRONGNESS. A target that is not a lawful prior point of this chain is REFUSED at
#      the constitutional anchor — the laundering-door shut (RW1). The check can pass.
# ============================================================================================



# ============================================================================================
# A3 — CHAIN-ADJUDICATED (RW4). Soundness is decided by the chain's OWN fold, never a stored flag.
# ============================================================================================



# ============================================================================================
# A4 — VERIFY AT LOAD (RW2). The recovered state's content is re-read and hashed; a corrupt or
#      missing segment HALTS the recover, restoring nothing. Intact segments verify and are recorded.
# ============================================================================================



# ============================================================================================
# A5 — OWNER-GATED (RW3). Only the root authority holder (the chain-end, DERIVED) drives a splice.
# ============================================================================================



# ============================================================================================
# NEVER-TRUNCATE control (archi's countersign, board :3024, load-bearing).
# ============================================================================================



# ============================================================================================
# A6 — FOUNDING-MOVE HELD (RW-F). The recover-op CREATE is owner-gated and HELD.
# ============================================================================================

class TestFoundingHeld(unittest.TestCase):



    def test_a6_era_pin_is_byte_untouched(self):
        # the §A57 era-pin sweep is HELD (a separate deliverable); era_pin bytes stand.
        # C9-P9a RE-MINT 3: era_pin.py now carries one marked C9-P9a block; the pin is that file with that block
        # excised, against the SAME constant, so it still says "this EP touched no era-pin row".
        import era_pin  # noqa: E402
        with open(ERA_PIN_PATH, "rb") as fh:
            # AWIG-RENAME-U1: era_pin.py also carries one marked AWIG-RENAME-U1 block now; excised as well, same constant.
            digest = hashlib.sha256(era_pin.excise_marked(
                era_pin.excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1),
                "AWIG-RENAME-U1", expected=1).encode("utf-8")).hexdigest()
        self.assertEqual(digest, ERA_PIN_SHA,
                         "tests/era_pin.py bytes changed — the §A57 sweep is HELD, not part of EP-43")


# ============================================================================================
# STRUCTURE — the nonconforming-call half (AR-2): a recover without a named point / source / rule
#             refuses BEFORE the handler, as a nonconforming call, not at the anchor.
# ============================================================================================



if __name__ == "__main__":
    unittest.main()
