# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# device a witness row has seen, but no establishing act has named, is PLACED by its own computed
# fingerprint — reading "witnessed, not established" with the witnessing row's seq beside it as computed
# content; the fingerprint RESOLVES to an established actor's own place the moment an act cites the
# witness, and never becomes a name by itself; hardware now decides yes/no for a device-bound actor, a
# program, an ai, a system actor, unchanged for a person; the identity token gains a tenth leaf, present
# only for a device-bound actor) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive
# capability. Validate by building/reading, never by attack. Full declaration: SCOPE-STATEMENT.md.
"""C8 P19b (ii-c-2) acceptance — THE WITNESSED DEVICE, PLACED.

planning/exec/C8-P19b-FINGERPRINT-ii-c-2-THE-WITNESSED-DEVICE-PLACED.md sha256
5a18ffcd257458b127dd80defd81cd72e0a65a2220ac9f9bfe71dd036e214241; archi :5509 (option A, the family
separation), :5725 (the three shapes upheld, two precisions), countersign :5729. mtr authors; archi
countersigns (YELLOW founding); mgr dispatches in-session on the host, sole pack editor.

  A0  THE REACH AND THE ERA, BEFORE ANY EDIT: familiar_names for one actor of each class (human,
      program, ai, system), driven in a fresh world against the git-archived PRE-UNIT tree (BASE_REV)
      and the live tree, is UNCHANGED — pack:familiar-names' own regions already enumerate BOTH founded
      axis-hardware values (yes, no) for every region but "firmware" (which wants only "yes"), so
      hardware moving out of "unread" disqualifies no region. Every existing pin of the 9-tuple of
      unread names, a hardware reading, or nine token leaves is named and re-pointed (§A57, this unit's
      own sweep, evidenced separately). No driver class exists on this tree (pack:actor-classes closes
      to exactly human/ai/program, K12) — no reader is invented for one. No era-pinned test world's
      record carries a witness row that ANY standing code path ever queries place_of with as an actor
      name (place_of is called with real actor ids throughout; only THIS unit's own test constructs a
      fingerprint-as-actor-name call, against a FRESH, non-era-pinned world whose pack already founds
      the tenth name) — so no era world is at risk of the new membership check refusing it.
  A1  THE WITNESSED DEVICE IS PLACED BY ITS FINGERPRINT: a governed OBSERVE-DEVICE block witness row
      (traits with serial and wwn), no establishing act — place_of(fp) reads all six
      {"unread": "witnessed, not established", "witness": <seq>}; no_token_reason(fp) is that name; a
      second witness row of the SAME device keeps the EARLIEST seq. PLANT (L19): the per-kind object
      "device:block" instead of the fingerprint would make a second, different block device resolve to
      the first's witness.
  A2  ESTABLISHED, THE FINGERPRINT RESOLVES AND NEVER NAMES: CREATE-ACTOR("disk-a", witnessed_at=seq)
      makes place_of(fp) == place_of("disk-a"), hardware "yes", and no row anywhere carries fp as an
      actor name or object. PLANT: an establishing branch keyed "actor": fp reds the resolution check.
  A3  HARDWARE BOTH WAYS: a program (installed), an ai, SYSTEM read "no"; a human reads unread,
      unchanged; a device-bound actor reads "yes". PLANT: hardware "yes" for every established actor
      reds the program.
  A4  THE TENTH LEAF, BOTH WAYS: disk-a's token carries rows/device-fingerprint {row: seq, hash: fp};
      prove/verify reveal it alone and refuse a wrong root. A human's WHOLE token is byte-identical to
      the pre-unit commit's (driven from a git-archived scratch checkout, BASE_REV 026b894b1, digest
      pinned). For a program and SYSTEM — whose hardware reading MUST move per §2 item 3, a fact this
      test discloses rather than papers over — the leaf SET stays the pinned nine paths (no tenth leaf
      for a non-device actor) and every leaf OTHER than place/hardware is unchanged; PLANT: the tenth
      leaf added unconditionally reds a human's leaf-set check.
  A5  THE FOUNDING MOVES BY EXACTLY THIS: the pack diff is seq 261's tenth level plus its appended text
      sentence, verbatim, plus founding_version; install._validate re-driven; op-population/OP_CHECKS/
      ATTESTED_MEMBERS unchanged (97/19/90); the bump-attestation line present in BUILD-PROGRESS.
  A6  LEDGER: the per-module sweep is evidenced separately (planning/evidence/C8-P19b-FINGERPRINT-ii-c-2/
      full-sweep-log.txt), isolation-clean; not re-run inline here (a process-per-module sweep does not
      belong inside one unittest module).

Register: an OS's device identity, placed by its own witnessed fingerprint until a deliberate act
establishes it, validated by building and reading, never by attack (governance-work-method).
"""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
if HERE not in sys.path:
    sys.path.insert(0, HERE)


import test_c8_p19b_fingerprint_ii_a as _FPIIA  # noqa: E402 — reused host-side writer, never re-derived

#: HEAD immediately BEFORE this unit's own edits (the founding was 1.81.0 / 67d17f8a at this exact
#: commit, confirmed by direct read at dispatch) — the "pre-unit commit" A4's human byte-identity check
#: is driven against, via `git archive` into a scratch dir (never a worktree, never a checkout of the
#: live tree — the era_pin.py / test_c8_p13_declared_overlap.py precedent for a code-level, not just a
#: pack-level, before/after diff).
BASE_REV = "026b894b1beb516a7fc9c7a238eef5292190463d"

#: The plan's §2 item 1 sentence, appended verbatim to pack:place-unread-names' `text` (never
#: re-composed — this is the SAME literal the pack edit and its era-byte-compare re-points use).
APPENDED_TEXT = (" The tenth name, 'witnessed, not established', names a device a witness row has "
                 "seen that no establishing act has named: it is placed by its computed fingerprint, "
                 "with the witnessing row's seq carried beside the name as computed content, never "
                 "inside it.")
NEW_LEVEL = "witnessed, not established"

NINE_PATHS = {"place/category", "place/tags", "place/single-or-organisation", "place/seen", "place/ruled",
              "place/hardware", "rows/establishment", "rows/install", "rows/bound-key"}

#: Driven ONCE at authoring time (this turn), from a `git archive BASE_REV -- src tests` scratch tree
#: booted with the SAME fixture sequence `_standard_observing_world()` below performs (register the
#: observe ops, THEN login owner/alice — ii-c-1's own idiom, see that helper's docstring), compared
#: byte-for-byte against the live code's own token for the SAME actor in the SAME sequence — see A4's
#: own test. A human carries no install row, so nothing here is wall-clock-dependent.
OWNER_TOKEN_PRE_UNIT = "sha256:68173abb276d08cdcae248a8d1b846dc3af1582de98cf87b88e72c680513b989"
#: C9-P5a re-pin (was 324a5a9c): the founding gained one row (genesis seq 268), so alice's establishing
#: CREATE-ACCOUNT moved seq 284 -> 285 and her rows/establishment leaf with it. DRIVEN: the live code over the
#: live pack minus step 26-install-press-op reproduces 324a5a9c exactly (planning/evidence/
#: C9-P5a-THE-PRESS-FOUNDED/token-drive.txt); the owner's token is unmoved.
#: C9-P5b re-pin (was 7b4d4bdd): one more appended founding row (genesis seq 269, op:INSTALL-WRITE) moved alice's
#: CREATE-ACCOUNT seq 285 -> 286. DRIVEN: the live code over the live pack minus step 27-install-write-op reproduces
#: 7b4d4bdd exactly (planning/evidence/C9-P5b-THE-WRITE-FOUNDED/token-drive.txt); the owner's token is unmoved.
#: C9-P9f re-pin (was cbb09774): seven more appended founding rows (genesis seq 270-276, step 28-survival-rows) moved alice's
#: CREATE-ACCOUNT seq 286 -> 293. DRIVEN: the live code over the live pack minus step 28-survival-rows reproduces
#: cbb09774 exactly (planning/evidence/C9-P9f-THE-SURVIVAL-FAMILYS-ONE-FOUNDING-STEP/token-drive.txt); the owner's token is unmoved.
ALICE_TOKEN_PRE_UNIT = "sha256:f89846442f226d9ad645bbfe184df5e1bba8cb1f02417c778f062fb1b95346cb"



def _block_row(model="QEMU HARDDISK", serial="P19C2-BLOCK-A", sectors=132097,
               wwn="0x5000c500a1b2c3d4", present=True):
    fields = {"present": present, "model": model, "serial": serial, "sectors": sectors, "wwn": wwn}
    return _FPIIA._dd("block", **fields)



# ================================================================================================ A5
class A5TheFoundingMovesByExactlyThis(unittest.TestCase):



    def test_the_bump_attestation_line_is_present_in_build_progress(self):
        expected = "THE FOUNDING MOVED 1.81.0 -> 1.82.0 (MINOR). Pack sha256 " \
                   "8aef581bd73bbfcbc47c57d7a50d85f2dda8476c2ad153a41e3101c141353458 ."
        path = os.path.join(ROOT, "planning", "build", "BUILD-PROGRESS_v3.md")
        with open(path, encoding="utf-8") as f:
            content = f.read()
        self.assertIn(expected, content, "the exact bump-attestation line is missing from BUILD-PROGRESS")



if __name__ == "__main__":
    unittest.main()
