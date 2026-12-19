# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (the carried record the install leaves on the disk, framed with a stated header at a stated
# offset, and the freshly founded world's first act: one receipt of that carried record through the receipt
# machinery the probe's return already uses). Hosted estate only: every disk is a regular file under each
# test's own scratch folder; no body, no guest, no real device.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-P5d — THE INSTALLED WORLD'S FIRST BOOT (planning/exec/C9-P5d-THE-INSTALLED-WORLDS-FIRST-BOOT.md, RE-MINT 1,
sha256 5a36ce23; archi :6077 (C), countersign :6221, the carried-record fork ruled :6222; design/61 v0.21).

  A0   THE REACH -- the founding at the base (1.84.0, ddab5fe7, 99 ops) read era-honestly; the first boot is a
       tools/ file, never an attested member; the driven premise: a region-pen blob built by
       tests/test_c8_region_rows_return_by_receipt.py's `RegionReturnTestCase.open_p1` + `region.return_segment`,
       received on a SECOND freshly founded world that never cut the bundle, is RECORDED at head+1, and its
       grade reads None; the copier draws regions only from `carried` and puts nothing in the content store;
       the fixed offset collides with no P5c region and P5c's own disk is too small for it; this module spells
       neither literal the press-driver census (test_c9_p5a2 :171) greps for.
  A1   THE CARRIED RECORD LANDS FRAMED -- the unchanged copier walked end to end on this unit's OWN disk (sectors
       computed here from the frame's length), the framed record handed in as the one extra `carried` entry:
       GOVCARRY, the big-endian length and exactly the carried bytes at 1 MiB; the other regions and every
       outside byte as before; the OTHER disk unchanged.
  A2   THE FIRST BOOT, ONE RECEIPT, FIRST -- a second world (compose.build_full_kernel, genesis equal to the
       installing world's) runs `first_boot` on that disk: ONE RECEIPT, the next seq after the head read from
       the world just built, region-pen, keyless {digest, chain_head} with the carried record's own chain
       head, content_hash the carried bytes' address. A second `first_boot`: OpError COMM-LAW-CONTRACT naming
       RW-DOUBLE-RECEIPT, no second RECEIPT, ONE op-refused row (the full kernel's two dual-audit rows beside
       it, measured). TIMING: the installer's world holds no such receipt; the first boot shares no code
       path with the program.
  A3   THE REFUSALS, EACH ALONE, NOTHING WRITTEN -- magic wrong; a length overrunning the disk; kind not
       region-pen; a chain broken in the middle; a disk shorter than the offset. PLANTS (L19), one per
       refusal, each the guard's own line removed from the real source: the bad frame gets through and the
       check reds.
  A4   WHAT THE RECEIPT CLAIMS, AND WHAT THE GRADE READS -- `border.admitted_level` reads checks and
       disclosure_level, never from_sig; the region-pen receipt grades None and this unit does not raise it.
       (i) from_sig is exactly {digest, chain_head}, chain_head the test's own hash of the blob's last row;
       PLANT: a receipt recorded directly with another row's hash reds (i). (ii) the grade can differ: a
       dict checks map with a disclosure level grades non-None, moves with the checks, not with from_sig.
  A5   NOTHING ELSE MOVES -- founding pack, INSTALL-PRESS / INSTALL-WRITE / RECEIPT definitions, region.py,
       border.py, gate.py, opdefs.py, host_seam.py, the copier and its CENSUS.md byte-unchanged against the
       base. The per-module host sweep is the close's.
  A6   WHAT IS NOT CERTIFIED, NAMED -- measured: the stick's own segment kind (region-bundle) is REFUSED by
       the receipt machinery through `first_boot`, so this unit certifies the machinery over a stand-in
       region-pen blob only; the region-pen return cut AT INSTALL binds in the real-device era (:6222). Not
       built: the body's first boot, the carrier's identity (keyless), the two-sided genesis check (Q5), a
       real installed disk a body boots, the person channel."""
import ast
import hashlib
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "tools", "install"))

import era_pin  # noqa: E402
import rebase_pin  # noqa: E402

#: HEAD immediately before this unit's own edits: founding 1.84.0, pack sha256 ddab5fe7 (driven at A0).
BASE_REV = "c3c0ba87136ea6dde26f3461001cc797f16b09bf"
BASE_PACK_SHA = "ddab5fe715d3dafce3849b60c2f04d10a10fa1cc4ae496e4523b6648ce5f601f"
#: C9-P9f re-pin (founding 1.84.0 -> 1.85.0): the live pack's hash, read at the world that boots in A2; the base's stays above.
LIVE_PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
#: C9-P9f re-pin (era-honest, the closed range archi :6397): the last commit before the founding moved on, at which this unit's
#: pack claim ("the founding pack is byte-unchanged since BASE_REV") is read; the live file is no longer that pack.
PACK_RANGE_END_REV = "62748329a4ebf73f5143a23365e7d86f1229b18e"
FIRST_BOOT_PATH = "tools/install/first_boot.py"



def _sha(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _pattern(size):
    """The target's foreign bytes, the test's own: no zero runs a frame could hide in."""
    unit = bytes((i * 11 + 7) % 249 + 1 for i in range(997))
    return (unit * (size // len(unit) + 1))[:size]


def _receipts(store):
    return [e for e in store.all() if e.get("action") == "RECEIPT"]



# ================================================================================================ A3
def _refusal_faults(store, run, exc_name, says):
    """A CHECK THAT CAN FAIL: runs `run()` and returns the faults against "refused by name, nothing written":
    a receipt recorded, an exception of another class, a message not naming the defect, a row added."""
    faults = []
    n = len(store.all())
    try:
        out = run()
        faults.append("not refused: %s %s recorded" % (out.get("action"), out.get("seq")))
    except Exception as exc:  # noqa: BLE001 -- the class is the thing checked
        if type(exc).__name__ != exc_name:
            faults.append("refused as %s, not %s: %s" % (type(exc).__name__, exc_name, exc))
        elif says not in str(exc):
            faults.append("refused without naming %r: %s" % (says, exc))
    if len(store.all()) != n:
        faults.append("%d row(s) written" % (len(store.all()) - n))
    return faults


def _planted_first_boot(old, new):
    """THE REAL tools/install/first_boot.py with ONE guard line replaced (the edit must hit exactly once),
    executed in a fresh namespace; returns its `first_boot`."""
    path = os.path.join(REPO, FIRST_BOOT_PATH)
    with open(path, encoding="utf-8") as f:
        src = f.read()
    assert src.count(old) == 1, "plant edit does not hit exactly once: %r" % old
    ns = {"__name__": "first_boot_plant", "__file__": path}
    exec(compile(src.replace(old, new), "<first_boot plant>", "exec"), ns)
    return ns["first_boot"]



# ================================================================================================ A5
class A5NothingElseMoves(unittest.TestCase):

    def _pair(self, path):
        with open(os.path.join(REPO, path), encoding="utf-8") as f:
            live = f.read()
        # AWIG-RENAME-BULK: the base text is the rebase commit's; the same excisions/substitutions below apply to BOTH sides.
        return era_pin.text_at(rebase_pin.REBASE_COMMIT, path, missing="assert"), live



    def test_the_first_boot_is_new_at_this_unit(self):
        with self.assertRaises(subprocess.CalledProcessError):
            era_pin.text_at(BASE_REV, FIRST_BOOT_PATH, missing="raise")



if __name__ == "__main__":
    unittest.main()
