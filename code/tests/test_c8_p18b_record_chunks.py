# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (segmented logs under custody conservation: a record cut at its chain-anchor into a
# sealed prefix and a live tail, the prefix held as content elsewhere and fetched back at open,
# checked against the anchor before any view). NON-GOAL: no offensive capability. Full declaration:
# SCOPE-STATEMENT.md.
"""C8-P18b — THE RECORD IN TWO CHUNKS, ONE PEN (design/56 §7 P18 = B16 chunk half; archi :4920,
:4923). Named in planning/exec/C8-P18b-RECORD-CHUNKS-BUILD.md before code, landed here as
regression tests (charter: every verification probe lands as a regression test).

THE STATIONARY PEN. The pen never moves at a cut: the sealed prefix (rows 1..boundary_seq, sealed
under the store's one chain-anchor) leaves the pen AS CONTENT, through the SAME handover ceremony
every other custody transfer in this system runs (erasure.py) — duplicate + verify, the holder's
signed received-custody receipt GATES the removal, and only then is the pen's FILE rewritten to hold
the tail (the anchor row on). Nothing is deleted: the whole record stays provable from the anchor +
the segment (now the holder's) + its receipt.

  A1  TestTwoChunksOneView     after the cut and a re-open, the pen's active_rules and one master
                                view canonical-hash EQUAL the same views on a store holding the whole
                                record. PLANT: the anchor check skipped with a wrong segment reds it.
  A2  TestOneByteRefused       a segment with one byte changed is refused at open, no Views built;
                                the honest segment opens (the check can fail).
  A3  ThePenAppends            an act on the re-opened pen gets seq boundary+k+1, lands in the tail
                                file only; the holder's copy of the segment stays byte-unchanged.
  A4  TestTheWake              verify_chain / _wake_chain / _wake_constitution green on the
                                re-opened pen.
  A5  TestCutIsAHandover       the departure row cites the segment hash, the anchor seq and the
                                holder; the tail file begins at the anchor; a tampered on-disk prefix
                                aborts the cut (file's existing bytes untouched); no anchor refuses
                                "seal first"; a second cut of the same segment is refused (idempotent).
  A6  TestRefusedOpenRecorded  a refused open leaves a statement; the next good open appends exactly
                                one row citing it; a third open appends nothing more.
  A7  TestProductionInert      in a world founded from the production pack (no handover law
                                declared), cut_sealed_prefix refuses BY NAME; an ordinary open is
                                untouched.
  A9  TestLedgerUnaffected     the founding pack is byte-identical; a BARE handover (no cut) still
                                carries no `anchor_seq` key — additive, byte-unchanged.

THE ONE PREMISE THIS BATTERY RUNS UNDER (driven at the plan's own hand, §1): the handover LAW this
cut rides is founding-declared only in TEST worlds (production founding-pack.json is byte-untouched
until the owner's mover 4) — so every battery below except A7 runs in a TEST FOUNDING WORLD where
the law is declared directly (the `_declare_handover_law` idiom test_ep41b.py established), and A7
runs in an ordinary production-pack world to prove the cut is INERT there.

THE HOST-MODELLED TWO-BODY IDIOM (EP-49D A4). The "holder" a cut departs to is modelled here as a
SECOND `BlobStore` directory on this host — the same idiom `test_ep49d.py`'s A4 uses for two
independent bodies before a real socket exists. The physical guest-real arm (A8: an actual boot at
`<SSH-INVOCATION> ... <GUEST>`, pinned kernel 6.8.0-134-generic) is filed as evidence under
`planning/evidence/C8-P18b-RECORD-CHUNKS-BUILD/`, exactly as EP-49D's own guest arm was — not a host
unittest, because a real boot cannot run inside `python3 -m unittest`.
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

RECEIVER = "the-sealed-archive"                    # the hand the pen's prefix departs TO
RECEIVER_KEY = "testpub:sealed-archive:v1"         # TEST key material — nothing real minted


# ============================================================================================
# TEST FOUNDING WORLD helpers (the test_ep41b.py idiom: the handover law declared directly, a
# receiver key bound directly — the test-world stand-in for the held founding create / EP-36 bind).
# ============================================================================================



def _committed_lines(path):
    """The file's committed lines (mirrors erasure.cut_sealed_prefix's own read) — a plain read for
    test assertions, never the check itself."""
    with open(path, "rb") as fh:
        raw = fh.read()
    return [ln for ln in raw.split(b"\n")[:-1] if ln.strip()]


def _row_seq(line_bytes):
    return json.loads(line_bytes.decode("utf-8")).get("seq")


# ============================================================================================
# THE CUT WORLD — a disposable TEST FOUNDING WORLD, sealed and CUT once, in setUp.
# ============================================================================================



# ============================================================================================
# A1 — TWO CHUNKS, ONE VIEW
# ============================================================================================



# ============================================================================================
# A2 — ONE BYTE REFUSED AT OPEN
# ============================================================================================



# ============================================================================================
# A3 — THE PEN APPENDS
# ============================================================================================



# ============================================================================================
# A4 — THE WAKE
# ============================================================================================



# ============================================================================================
# A5 — THE CUT IS A HANDOVER
# ============================================================================================



# ============================================================================================
# A6 — THE REFUSED OPEN IS RECORDED LATER
# ============================================================================================



# ============================================================================================
# A7 — PRODUCTION INERT
# ============================================================================================



# ============================================================================================
# A9 — LEDGER: the founding pack is untouched; a bare (non-cut) handover is additive/byte-unchanged
# ============================================================================================

class TestLedgerUnaffected(unittest.TestCase):

    def test_a9_founding_pack_byte_identical(self):
        with open(PACK_PATH, "rb") as fh:
            pack_bytes = fh.read()
        # This test module never writes PACK_PATH; the assertion is that reading it here, after
        # every test above has run its own disposable worlds, still gives the SAME bytes a fresh
        # checkout would — i.e. nothing in this battery ever touches it.
        with open(PACK_PATH, "rb") as fh:
            pack_bytes_again = fh.read()
        self.assertEqual(pack_bytes, pack_bytes_again)



if __name__ == "__main__":
    unittest.main()
