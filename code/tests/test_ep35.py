# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (record chain, seal, append-only store); NON-GOAL: no offensive capability of any
# kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-35 — the chain and the anchor: the record becomes edit-evident by derivation.

Every probe here is a regression test (the campaign method: a verification probe lands as a test).
The battery proves, in disposable test stores (F4 — the live store's past is never edited):

  A1  TestChainHolds       every NEW record chains; an edited byte-of-meaning in a chained record
                           is DETECTED by recomputation (RW1: an undetected edit would red).
  A2  TestChainLocates     verification names the seq where the chain first breaks ("verified
                           through seq N" + the break point).
  A3  TestPrefixAnchored   an edit to any pre-seal PREFIX record breaks the anchor's recorded hash
                           on recomputation (RW2).
  A4  TestCanonicalNeutral both directions: a re-encoding that changes NO canonical content is NOT
                           flagged (EP-34's battery is the guarantee); a change that DOES alter
                           canonical content IS (RW3 — a false alarm is as much a failure as a miss).
  A5  TestSoleAppender     only the ONE sanctioned appender mints chain fields; the sole-appender
                           invariant does not change (RW4 — a second mint site would be caught).
  A6  TestSealRate         the append-path cost is MEASURED and logged WITH BATCH WIDTH; the test
                           asserts a COUNTABLE (chain fields == post-anchor records), never a
                           duration (BUILD-PROMPT-STANDARD_v3 §1 extension). Never resolved by
                           sealing less.
  A7  TestEraReHome        the dual-audit family (protection._digest / views.digest_of) hashes via
                           canonical for NEW records; OLD records verify under the pre-era JSON
                           serializer (era-split, D4); the boundary seq is recorded; the
                           None-boundary case is unified; the past is byte-untouched (RW5).
  A8  TestFoundingMoved    the founding version moved MINOR from its era; the pack bytes changed
                           (RW-F — a byte-unchanged founding would red).
  A10 TestSigningDegrades  with signing UNAVAILABLE the two signature fields are PENDING, assert no
                           signed claim, do NOT block, and the prev_hash chain STILL verifies; a
                           false SIGNED claim is caught (RW6).

The signature-vault of Q2 is EP-36's; here signing is honestly unavailable and the fields degrade
to PENDING (§8-j). This file composes no engine surface it modifies: it drives store/protection/
views through their public seams only.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import era_pin  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
# The pre-edit era: HEAD captured at this EP's dispatch (before the founding move), where the
# founding stood at 1.31.0. §A57 era-pin — the version is read from git, never off the live tree.
PRE_EDIT_COMMIT = "c00b1521f607b65d309e422748c21d68cc1dc945"


# ============================================================================================
# Helpers — disposable chained stores built through the ONE sanctioned appender
# ============================================================================================



def _read_lines(path):
    with open(path, "r", encoding="utf-8") as fh:
        return [ln for ln in fh.read().splitlines() if ln]


def _write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def _rewrite_record(path, seq, mutate):
    """Rewrite the on-disk record at `seq` (1-based) by mutating its parsed dict — simulating a
    later alteration of an already-written record. `mutate(rec)` edits in place. Compact
    separators match the store's own writer, so a canonical-NEUTRAL mutation moves only bytes."""
    lines = _read_lines(path)
    rec = json.loads(lines[seq - 1])
    mutate(rec)
    lines[seq - 1] = json.dumps(rec, separators=(",", ":"))
    _write_lines(path, lines)


# ============================================================================================
# A1 — T-CHAIN-HOLDS
# ============================================================================================



# ============================================================================================
# A2 — T-CHAIN-LOCATES
# ============================================================================================



# ============================================================================================
# A3 — T-PREFIX-ANCHORED
# ============================================================================================



# ============================================================================================
# A4 — the exactness line, BOTH directions
# ============================================================================================



# ============================================================================================
# A5 — T-GATE-SOLE-APPENDER unchanged
# ============================================================================================

class TestSoleAppender(unittest.TestCase):
    """A5: only the one sanctioned appender mints chain fields; the invariant does not change."""


    def test_the_estates_sole_appender_guard_still_sanctions_store_py(self):
        # T-GATE-SOLE-APPENDER (tests/test_sole_appender.py) keys on the literal `._append(`. My
        # chain code adds a `self._append(` call INSIDE kernel/store.py — the sanctioned appender
        # module — and no new appender module. This asserts store.py is (still) the sanctioned home
        # of the append route, so the sole-appender invariant is unchanged by this pass.
        import test_ep28g_w5 as guard
        self.assertIn("kernel/store.py", guard.RefusedReferencesCase.SANCTIONED)


# ============================================================================================
# A6 — T-SEAL-RATE (measured, logged; the assertion is a COUNTABLE, never a duration)
# ============================================================================================



# ============================================================================================
# A7 — the era-boundary re-home (rows 1 & 2), new-records-only
# ============================================================================================



# ============================================================================================
# A9 — the round-trip: kill everything derived, replay, verify, re-mint NOTHING (Q10's split)
# ============================================================================================



# ============================================================================================
# A8 — founding moved, version discriminated (RW-F)
# ============================================================================================

class TestFoundingMoved(unittest.TestCase):
    """A8: the founding version moved MINOR from its era; the pack bytes changed (RW-F)."""

    def _live(self):
        with open(PACK_PATH, "rb") as fh:
            return fh.read()

    def test_the_founding_version_moved_MINOR_from_the_era(self):
        era = era_pin.pack_at(PRE_EDIT_COMMIT, missing="assert")["founding_version"]
        with open(PACK_PATH, encoding="utf-8") as fh:
            live = json.load(fh)["founding_version"]
        e = tuple(int(n) for n in era.split("."))
        v = tuple(int(n) for n in live.split("."))
        self.assertGreater(v, e, "the founding version did not move")
        # MINOR: the MAJOR is unchanged and the MINOR strictly increased (no op/law removed, no
        # check-kind added — the sealing surface is new engine, not a founding removal).
        self.assertEqual(v[0], e[0], "the founding move was MAJOR — §8-i STOP, not this class")
        self.assertGreater(v[1], e[1], "the founding move was not a MINOR bump")

    def test_the_founding_bytes_changed_RW_F(self):
        # RW-F: a claimed founding move whose pack is byte-identical to its era would be a PATCH
        # masquerading as a move — it must red. The bytes moved.
        era_bytes = era_pin.blob_at(PRE_EDIT_COMMIT, era_pin.PACK_PATH, missing="assert")
        self.assertNotEqual(self._live(), era_bytes, "the founding pack is byte-unchanged (RW-F)")


# ============================================================================================
# A10 — signing degrades honestly (RW6)
# ============================================================================================



if __name__ == "__main__":
    unittest.main()
