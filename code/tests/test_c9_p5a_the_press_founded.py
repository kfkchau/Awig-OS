# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (one founded operation, the owner-present decided act that consents to writing one named
# disk; it cites a layout item, the device's identity row and the layout hash the consent was given
# against). Hosted estate only, no body, no guest, no disk. NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""C9-P5a — THE PRESS FOUNDED (planning/exec/C9-P5a-THE-PRESS-FOUNDED.md, RE-MINT 1, frozen 78fe8eaa;
archi :6080, ruling :6122, countersign :6124).

  A0  THE REACH — the base founding (1.82.0, 8aef581b) carries no INSTALL-PRESS; a world founded from it
      refuses the op as unknown (the rowless absence); the counts the bump moves.
  A1  THE PRESS, ADMITTED — identity row, install-layout item, INSTALL-PRESS as the owner -> ONE row.
  A2  THE FOUR REFUSALS, EACH ALONE — each refused by name with a recorded refusal row, no press row; one
      PLANT per refusal (L19) admits the bad call.
  A3  THE ORDER — (a) standing press, (b) no layout cited, (c) changed layout, (d) identity-less device;
      four driven pairs, and two plants (the step moved ahead of the handler; (c) moved ahead of (b)).
      The C9-P5a first attempt's order_probe.py, landed: on the template op (DECIDE-DRAFT) a declared
      check is named before the gate step.
  A4  THE FOUNDING FORM — one appended step, the new row at genesis seq 268, op-population 97 -> 98,
      OP_CHECKS 19, ATTESTED 91, version 1.82.0 -> 1.83.0 attested in BUILD-PROGRESS.
  A5  NOTHING ELSE MOVES — DECIDE-DRAFT's row, CREATE-INFO's handler, the draft-decision step and
      region.restate_received_devices byte-unchanged against the base revision.
  A6  NOT CERTIFIED (named, not tested): that the owner is at a keyboard (the person channel), that the
      layout is the machine's real layout (the survey), and that a standing press ever ends (nothing
      consumes it yet).

THE LAYOUT HASH FORM: "sha256:" + hex sha256 of the layout item's object text, the estate's one hash
spelling (kernel.canonical.canonical_hash's shape), derived at the act and never stored on the item."""
import ast
import copy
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
import test_c8_p19b_fingerprint_ii_c_2 as _C2  # noqa: E402 — the witnessed-device fixture, reused, never re-derived

OP = "INSTALL-PRESS"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
#: HEAD immediately before this unit's own edits: founding 1.82.0, pack sha256 8aef581b (driven at dispatch).
BASE_REV = "9b04153b1ca07b1dff82130d910bb5e989f19697"
BASE_SHA = "8aef581bd73bbfcbc47c57d7a50d85f2dda8476c2ad153a41e3101c141353458"
LIVE_VERSION = "1.83.0"
#: C9-P5b re-pin (§A57, era-honest): the founding moved on to 1.84.0 (one more appended step, op:INSTALL-WRITE at
#: genesis seq 269), so this unit's own landing is read at the revision just before that move (pack e475616c),
#: and the live pack is checked to still carry that landing byte-equal as its prefix.
LANDED_REV = "8fbcec6c95ea8b765feb2d783da701cec7048596"

N_STANDING = "a press already stands"
N_NO_LAYOUT = "no layout cited"
N_CHANGED = "the layout changed"
N_NO_IDENTITY = "has no identity"


def _layout_text(device, layout=None):
    return json.dumps({"kind": "install-layout", "device": device,
                       "layout": layout if layout is not None else {"partitions": [{"n": 1, "size": "all"}]}},
                      sort_keys=True, separators=(",", ":"))


def _hash(text):
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def _presses(store):
    return list(store.by_action(OP))


def _refusals(store):
    return [e for e in store.all() if e.get("action") == "op-refused"]



def _one_byte_off(h):
    return h[:-1] + ("0" if h[-1] != "0" else "1")



PLANT_NO_B = (('if rec is None or rec.get("action") not in self.views.DRAFT_ITEM_ACTIONS:', "if False:"),
              ("if (not isinstance(doc, dict)", "if False and (not isinstance(doc, dict)"))
PLANT_NO_C = (('if layout_hash != "sha256:"', 'if False and layout_hash != "sha256:"'),)
PLANT_NO_D = (("if self.views.device_of(device) is None:", "if False:"),)



# ================================================================================================ A4
class A4TheFoundingForm(unittest.TestCase):



    def test_the_bump_is_attested_in_build_progress(self):
        with open(os.path.join(REPO, "planning", "build", "BUILD-PROGRESS_v3.md"), encoding="utf-8") as f:
            self.assertIn("THE FOUNDING MOVED 1.82.0 -> 1.83.0 (MINOR).", f.read())


# ================================================================================================ A5
def _fn_segment(source, cls, name):
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and (cls is None or node.name == cls):
            for sub in ast.walk(node):
                if isinstance(sub, ast.FunctionDef) and sub.name == name:
                    return ast.get_source_segment(source, sub)
        if cls is None and isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(source, node)
    return None



if __name__ == "__main__":
    unittest.main()
