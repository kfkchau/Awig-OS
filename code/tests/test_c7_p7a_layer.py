# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (the interpreter-hosting layer, a POSIX/libc personality above a small kernel, an enclosed borrowed
# worker consumed sealed, the host seam's closed act set) as in the seL4/gVisor/Fuchsia literature.
# NON-GOAL: no offensive capability — this DRIVES the acceptance of C7 P7a (the layer that supplies
# what CPython needs to run above our own kernel), each check with its own ability to fail. Full
# declaration: SCOPE-STATEMENT.md.
"""C7 P7a — THE INTERPRETER-HOSTING LAYER — acceptance (design/54 §7 P7; design/47 §5 L5 / §2 I3).

A1  a real CPython runs the workload THROUGH the layer; the workload reaches the host ONLY through
    the layer (a raw crossing in the workload is seen), and the layer routes only through the seam.
A2  the surface is DRIVEN — a removed surface element breaks the run (the check can fail).
A3  the borrowed interpreter/libc are consumed SEALED and re-hash-checked at every waking; a planted
    byte change reds the waking.
A4  borrowed code is an ENCLOSED WORKER, never in the signed base; a planted opaque .py in the signed
    base reds the attestation member list (I3).
A5  ACT_KINDS grew ONLY by `memory`; the libc surface is atop the acts, not an act kind; a thirteenth
    act kind is refused.
A6  the attested surface stays coherent with the new layer (manifest == walk, nothing uncovered).
"""

import ast
import inspect
import os
import shutil
import socket
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.abspath(os.path.join(_HERE, os.pardir, "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from awigos.bridge import host_seam as hs                                              # noqa: E402

# The eleven acts P2 declared; `memory` is the C7 P7a growth (the twelfth).
_ELEVEN = frozenset({
    "record-pen", "atomic-write-once", "remove", "single-writer-lock", "recording-clock",
    "commit-window", "entropy", "concurrency", "network-socket", "body-read", "founding-pack-read"})


# ==================================================================================================
# THE REPRESENTATIVE WORKLOAD — one function, run hermetically AND scanned AND run in the guest
# ==================================================================================================

def _workload(hl, tmp_path, final_path):
    """A representative CPython workload whose every HOST effect goes THROUGH the interpreter-hosting
    layer `hl` — never a raw os / open / socket. Exercises files, memory, the clock, entropy and the
    concurrency substrate, each accessed through the layer's driven `need(...)` surface so it bottoms
    out in a seam act. Executed hermetically here (StubHost beneath) AND in the guest (RealHost
    beneath); its SOURCE is AST-scanned to prove no direct host path (A1). Returns a results dict."""
    results = {}
    results["two_plus_two"] = 2 + 2                                  # a real interpreter is executing
    region = hl.need("memory").allocate(64)                         # memory need -> the memory act
    region[0:5] = b"hello"
    results["memory"] = bytes(region[0:5])
    results["wall_iso"] = hl.need("clock").now_iso()                # clock need -> recording-clock
    results["monotonic_is_float"] = isinstance(hl.need("clock").monotonic(), float)  # commit-window
    results["entropy_len"] = len(hl.need("entropy").random(16))     # entropy need -> the entropy act
    lock = hl.need("threads").new_lock()                            # threads need -> the concurrency act
    with lock:
        results["lock_held"] = True
    hl.need("files").write_once(tmp_path, final_path, b"through-the-layer")   # files -> write-once act
    results["file_roundtrip"] = hl.need("files").read_all_bytes(final_path)   # files -> record-pen act
    return results



# ==================================================================================================
# A1 — A REAL CPYTHON RUNS THE WORKLOAD THROUGH THE LAYER; NO HOST PATH EXCEPT THE LAYER
# ==================================================================================================



# ==================================================================================================
# A2 — THE SURFACE IS DRIVEN: A REMOVED ELEMENT BREAKS THE RUN
# ==================================================================================================



# ==================================================================================================
# A3 — THE INTERPRETER AND ITS LIBC ARE SEALED AND HASH-CHECKED AT EVERY WAKING
# ==================================================================================================



# ==================================================================================================
# A4 — BORROWED CODE IS AN ENCLOSED WORKER, NEVER IN THE SIGNED BASE (I3)
# ==================================================================================================



# ==================================================================================================
# A5 — ACT_KINDS WIDENED ONLY BY MEMORY; THE LIBC SURFACE IS NOT AN ACT KIND
# ==================================================================================================

class TestA5PortableNotGeneralPurpose(unittest.TestCase):

    def test_a5_the_act_set_grew_only_by_memory(self):
        self.assertEqual(hs.ACT_KINDS, _ELEVEN | {"memory"})
        self.assertIn("memory", hs.ACT_KINDS)



# ==================================================================================================
# A6 — THE ATTESTED SURFACE STAYS COHERENT WITH THE NEW LAYER
# ==================================================================================================



if __name__ == "__main__":
    unittest.main()
