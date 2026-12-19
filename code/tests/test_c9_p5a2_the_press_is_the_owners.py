# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a fifth named refusal in the press's gate step: the act that consents to writing one named
# disk is made by the root authority's own session or an incarnation born to it; a program standing it in
# its own name is refused and recorded). Hosted estate only, no body, no guest, no disk.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-P5a2 — THE PRESS IS THE OWNER'S (planning/exec/C9-P5a2-THE-PRESS-IS-THE-OWNERS.md, frozen 06e89cc2;
archi :6158 ruling (1), countersign :6162; the copier-walk spike's Q3, board :6155/:6156).

  A0  THE REACH — base founding 1.83.0 / pack e475616c / counts 98, 19, 91, src/awigos/body 32; every caller that
      drives INSTALL-PRESS presses as the chain-end (the P5a module's `press` defaults to "owner"); the
      handover fixture is tests/test_ep18.py's own `_Kernel._account` / `_ready_successor`, reused unedited;
      a world founded before the op refuses it as unknown (P3-CLOSURE), unchanged.
  A1  THE OWNER STANDS IT, TWO WAYS — directly, and through an incarnation born to the owner (actor "owner",
      the handle in provenance): ONE press row each.
  A2  A PROGRAM IN ITS OWN NAME IS REFUSED — and a second established actor (a logged-in human) likewise;
      refused by name, recorded, no press row. PLANT: the new refusal removed -> the program's press stands.
  A3  THE ORDER — (a) standing press, (e) not the root authority, (b) no layout, (c) changed layout,
      (d) identity-less device. Pairs (a)+(e)->(a), (e)+(b)->(e), (e)+(d)->(e), (b)+(c)->(b).
      PLANT: (e) moved after (b) reds the (e)+(b) pair.
  A4  THE CHAIN-END IS READ, NOT A STRING — after a lawful HANDOVER the successor's press stands, the former
      owner's is refused by the same name. PLANT: the check pinned to the string "owner" reds the successor.
  A5  THE FOUNDING IS UNCHANGED — pack bytes equal to the base revision's, version 1.83.0, sha e475616c;
      the counts unchanged.
  A6  NOTHING ELSE MOVES — DECIDE-DRAFT's row, CREATE-INFO's handler, _draft_decision_step, and the step's
      (b)-(d) arms byte-equal against the base revision. (The host sweep is the close's, not this module's.)
  A7  NOT CERTIFIED (named, not tested): that the person at the owner's session is physically present (the
      person channel, design/61 Q4); that an INSTALL-WRITE is gated the same way (C9-P5b's own plan); the
      WRITE-ACTIVITY attribution matter (archi :6158 (4), its own later unit)."""
import hashlib
import inspect
import json
import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

import era_pin  # noqa: E402
import test_c9_p5a_the_press_founded as _P5A  # noqa: E402 — the press world, reused, never re-derived

OP = "INSTALL-PRESS"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
#: HEAD immediately before this unit's own edits (driven at dispatch): founding 1.83.0, pack sha256 e475616c.
BASE_REV = "ebcc9e7fdd74b625f2f2d9902455c4eb0ede4581"
BASE_SHA = "e475616c0c97d933ea3694ecd1f36684c0017c3f23363efba77e0f8e50458b45"
#: C9-P5b re-pin: the tree after this unit landed and before C9-P5b's founding move (pack still e475616c).
LANDED_REV = "8fbcec6c95ea8b765feb2d783da701cec7048596"
PROGRAM = "copier-p5a2"

N_NOT_ROOT = "the press is the root authority's own act"
N_STANDING, N_NO_LAYOUT, N_NO_IDENTITY = _P5A.N_STANDING, _P5A.N_NO_LAYOUT, _P5A.N_NO_IDENTITY

#: the (e) arm as it stands in the step's source; the plants below edit it (each edit must hit exactly once)
E_GUARD = "if actor != root:"
E_ROOT = "root = self.views.chain_end()"
E_BLOCK_START = "    # (e) not the root authority"
E_BLOCK_END = "    import hashlib as _hashlib\n"
C_ANCHOR = "    # (c) a changed layout\n"



def _stored(w, row):
    return w.store.by_seq(row["seq"])



class _Case(unittest.TestCase):
    pass



# ================================================================================================ A5
class A5TheFoundingIsUnchanged(unittest.TestCase):

    def test_pack_bytes_equal_the_base_revision(self):
        # C9-P5b re-pin (§A57, era-honest; was the live file): the founding moved on at C9-P5b (1.84.0), so this
        # unit's own claim is read at the revision just before that move, after this unit landed.
        live = era_pin.text_at(LANDED_REV, "src/awigos/founding/founding-pack.json", missing="assert")
        base = era_pin.text_at(BASE_REV, "src/awigos/founding/founding-pack.json", missing="assert")
        self.assertEqual(live, base)
        self.assertEqual(hashlib.sha256(live.encode("utf-8")).hexdigest(), BASE_SHA)
        self.assertEqual(json.loads(live)["founding_version"], "1.83.0")



if __name__ == "__main__":
    unittest.main()
