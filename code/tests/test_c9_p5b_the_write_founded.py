# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (one founded operation, the act that performs the consented write onto one named disk, riding
# the write-ahead intent discipline: an intent row durable before the effect, one outcome row after; a closed
# map of named coded effect-tails bound onto founded definitions at registration). Hosted estate only: the
# disk is a regular file under each test's own scratch folder; no body, no guest, no real device.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-P5b — THE WRITE FOUNDED (planning/exec/C9-P5b-THE-WRITE-FOUNDED.md, RE-MINT 1, sha256 da42152d;
archi :6149, ruling A :6193 held :6195, countersign :6198).

  A0   THE REACH -- the base founding (1.83.0, e475616c) carries no INSTALL-WRITE; the registry probe the
       first attempt ran (founded == born-registered, none code-handled) lands here as a regression; the
       order probe (a declared check is named before a tail wrapped round the interpreter) lands here too.
  A1   THE WRITE, ADMITTED, AND READ BACK -- one intent row durable at the instant the effect fires (an
       observer inside the effect, through the host seam's own swap), one success row naming the press, the
       intent resolved; each region equals its artifact; every byte outside the regions unchanged.
  A2   THE FOUR REFUSALS, EACH ALONE -- recorded, no intent row, the target's sha unchanged; one PLANT per
       refusal (L19): each guard removed admits the bad call.
  A3   THE ORDER, AS PROVED -- (b) one write per press (the declared check, inside the interpreter) >
       (a) no standing press > (c) the target's shape > (d) the layout (the tail's own order). Pairs driven;
       two plants (the tail run ahead of the interpreter; (d) moved ahead of (c)).
  A3b  THE MAP, THE ERA PLANT, THE DEFERRAL -- the closed map walk (both directions, with plants), a tail
       bound to an unfounded name refusing at registration, a founded op absent from the map staying pure
       data; a 1.83.0 world refusing INSTALL-WRITE as unknown although the map holds its tail; the handler's
       result carrying the deferred effect with nothing written.
  A4   THE EFFECT FAILS, THE PRESS STANDS -- the target made unwritable after the first region (through the
       seam swap, in the test's own scratch): op-effect-failed with the partial outcome, the intent resolved,
       no success row, the press unchanged; a retry after the fault clears succeeds. PLANT: the intent's
       durability wait removed -> the observer sees no sync.
  A5   THE FOUNDING FORM -- one appended step at genesis seq 269, op-population 98 -> 99, OP_CHECKS 19,
       ATTESTED 91, 1.83.0 -> 1.84.0 attested; the press's fifth refusal named in the description paragraph.
  A6   NOTHING ELSE MOVES -- INSTALL-PRESS, DECIDE-DRAFT, CREATE-INFO, the intent family, host_seam.py,
       restate_received_devices and the census tool byte-unchanged against the base revision.
  A7   NOT CERTIFIED (named, not tested): other targets untouched as rows and the verification rows (P5c);
       the program's census and exit (P5c); the carried record's receipt (P5d); a positional write to a real
       device (the real-device binding); that the target file stands for a real disk (the survey, the person
       channel); INSTALL-WRITE's invoker beyond the ordinary authority step (the press's root-authority step
       has no write twin in this plan)."""
import ast
import hashlib
import inspect
import json
import os
import shutil
import stat
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

from awigos.bridge import host_seam  # noqa: E402
import era_pin  # noqa: E402
import rebase_pin  # noqa: E402
import test_c8_p19b_fingerprint_ii_c_2 as _C2  # noqa: E402 — the witnessed-device fixture, reused, never re-derived

OP = "INSTALL-WRITE"
#: HEAD immediately before this unit's own edits: founding 1.83.0, pack sha256 e475616c (driven at dispatch).
BASE_REV = "8fbcec6c95ea8b765feb2d783da701cec7048596"
BASE_SHA = "e475616c0c97d933ea3694ecd1f36684c0017c3f23363efba77e0f8e50458b45"
LIVE_VERSION = "1.85.0"  # C9-P9f re-pin (was 1.84.0): the live founding is now C9-P9f's; this unit's own landing is read era-honestly below
#: C9-P9f re-pin (§A57, era-honest, the precedent of C9-P5a's and C9-P5a2's own re-points): the commit that landed this unit's
#: founding (1.84.0, pack ddab5fe7, 27-install-write-op the last step); the landing claims below read the pack AS LANDED.
LANDED_REV = "ac22a66cee74be92b1369dde38aaa1b94cbcbd79"
LANDED_VERSION = "1.84.0"
SECTORS = 64                       # the test disk: 64 sectors x 512 = 32768 bytes
SIZE = SECTORS * 512
PATTERN = bytes((i * 7 + 3) % 251 for i in range(SIZE))   # a known foreign pattern, the test's own

N_ONE_WRITE = "a write is already done for this press"
N_NO_PRESS = "no standing press"
N_ABSENT_TARGET = "is absent"
N_NOT_REGULAR = "is not a regular file"
N_WRONG_SIZE = "sectors x 512"
N_ARTIFACT_ABSENT = "is absent from the content store"
N_BAD_HASH = "do not hash to its name"
N_PAST_END = "extends past the target's end"
N_OVERLAP = "two regions overlap"

_FIRST_IMAGE_DIRS = len(_C2._FPIIA._TMP_IMAGE_DIRS)


def tearDownModule():
    # the witnessed-device fixture writes its image under its own temp dirs; remove the ones this module made
    for d in _C2._FPIIA._TMP_IMAGE_DIRS[_FIRST_IMAGE_DIRS:]:
        shutil.rmtree(d, True)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _file_sha(path):
    with open(path, "rb") as f:
        return _sha(f.read())


def _layout_text(device, regions):
    return json.dumps({"kind": "install-layout", "device": device, "layout": {"regions": regions}},
                      sort_keys=True, separators=(",", ":"))


def _rows(store, action):
    return [e for e in store.all() if e.get("action") == action]


def _refusals(store):
    return [e for e in store.all() if e.get("action") == "op-refused" and (e.get("payload") or {}).get("op") == OP]



def _outside_sha(data, regions):
    """sha256 of every byte OUTSIDE the given (offset, length) regions -- computed by the test from its own
    pattern for the BEFORE side, never from the op."""
    keep = bytearray()
    pos = 0
    for off, ln in sorted(regions):
        keep += data[pos:off]
        pos = off + ln
    keep += data[pos:]
    return _sha(bytes(keep))


class _Spy:
    """Wraps the live host performer (bridge.host_seam.using -- the seam's own swap, never a mock of the gate
    or the store). Counts fdatasync; before each write_bytes runs an optional hook; records what an observer
    inside the effect sees at each write."""

    def __init__(self, inner, views=None, before_write=None):
        self._inner = inner
        self.views = views
        self.before_write = before_write
        self.fdatasync_calls = 0
        self.writes = 0
        self.seen = []

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def fdatasync(self, fd):
        self.fdatasync_calls += 1
        return self._inner.fdatasync(fd)

    def write_bytes(self, path, data):
        if self.views is not None:
            self.seen.append({"unresolved": dict(self.views.unresolved_intents()),
                              "syncs": self.fdatasync_calls})
        if self.before_write is not None:
            self.before_write(self.writes, path)
        self.writes += 1
        return self._inner.write_bytes(path, data)



# ================================================================================================ A5
class A5TheFoundingForm(unittest.TestCase):

    FIFTH = ("THE PRESS'S FIFTH REFUSAL, NAMED HERE (C9-P5a2; archi :6158, :6162; landed in code with no founding "
             "move): the press is the root authority's own act, so an INSTALL-PRESS whose actor is not the root "
             "authority (views.chain_end()) is refused by name citing CAP-IS-LAW, first in "
             "kernel.gate._install_press_step after the handler's standing-press check.")


    def test_the_fifth_refusal_sentence_landed_in_the_description_paragraph(self):
        live = era_pin.pack_at(LANDED_REV, missing="assert")   # C9-P9f re-pin (era-honest: this unit's landing; was install.load_pack())
        para = live["description"].split("\n\n")[0]
        self.assertIn(self.FIFTH, para)
        self.assertNotIn("draft", para.lower())



    def test_the_bump_is_attested_in_build_progress(self):
        with open(os.path.join(REPO, "planning", "build", "BUILD-PROGRESS_v3.md"), encoding="utf-8") as f:
            self.assertTrue("THE FOUNDING MOVED 1.83.0 -> 1.84.0 (MINOR)." in f.read(), "the bump is not attested")


# ================================================================================================ A6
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
