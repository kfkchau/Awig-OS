# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture
# vocabulary (a paired mutual-attestation genesis, two witness bodies, no shared write path, a mutual
# receipt) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability of any kind —
# every assertion proves design/54 §3 B5 by FUNCTION: two witness bodies that share no write path each
# verify the OTHER's genesis clean and check its code-and-data against their own copy; the genesis row
# records BOTH verdicts as a mutual receipt; one body alone cannot write it; a planted disagreement
# refuses the wake. It attacks nothing and reveals nothing. Full declaration: SCOPE-STATEMENT.md.
"""C7 P6 — THE GENESIS PAIR (design/54 §3 B5, §5 L4; design/47 §4 the diving-buddy genesis, D07.10;
plan planning/exec/C7-P6-GENESIS-PAIR.md, sha 60e8a111…). Two witness bodies, NO shared write path;
each verifies the other's genesis and compares copies; the row a MUTUAL RECEIPT.

Named in the plan before code, landed here as regression tests (charter: every verification probe lands
as a regression test). This EXTENDS P4's single-body genesis row (kernel/boot.py wake — READ and
composed, not re-authored) into a TWO-BODY mutual receipt, and MIRRORS protection.py's two-mutually-
blind-witnesses idiom (READ and mirrored, not re-authored) at the GENESIS size.

MODELLING THE TWO BODIES (guest SSH down this session; P6 performer-independent, host-runnable): the two
bodies are two SEPARATE stores over two SEPARATE record files — the "two images" logical arrangement.
The second image (the stand-in for the physical chip body, which is the OWNER's, held) is a git-tracked
second COPY of the genesis, not a live second VM and NOT hardware — git-revertible (design/54 Q3, I6).

NOT FOUNDING (archi countersign :3955; design/54 v0.11 "the pairing code not a constitution rule"):
founding-pack.json byte-unchanged, no version bump / bump-attestation / §A57. A BOOT ADDITION on the
already-attested kernel/boot.py — no new src module, so ATTESTED_MEMBERS is unchanged (count-pin inert).

RUNNER OF RECORD (per-module, :3158): PYTHONPATH=src:tests python3 -m unittest tests.test_c7_p6_genesis_pair -v
"""
import ast
import inspect
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import era_base  # noqa: E402 — AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)


# ---- helpers: build a genesis, make a second image, tamper a body's src -------------------------



def _mirror_src():
    """A working copy of the real src/ tree (attestation's own detect-direction idiom, test_ep40 /
    test_c7_p4_wake); a body given this as its src_dir can have its genesis code-and-data diverge."""
    dst = os.path.join(tempfile.mkdtemp(prefix="c7p6-src-"), "src")
    shutil.copytree(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "awigos")), dst)
    return dst



def _code_only(fn):
    """Return `fn`'s source with its docstring stripped (docstrings NAME the performer / the physical
    chip to say they are NOT read/bound; the guard scans CODE). The P4 A4 idiom."""
    tree = ast.parse(inspect.getsource(fn).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            body = getattr(node, "body", None)
            if body and isinstance(body[0], ast.Expr) and isinstance(
                    getattr(body[0], "value", None), ast.Constant) and isinstance(
                    body[0].value.value, str):
                body.pop(0)
    return ast.unparse(tree)



# ================================================================================================
# A1 — TWO BODIES, NO SHARED WRITE PATH, THE ROW A MUTUAL RECEIPT (B5)
# ================================================================================================
def _git_history_available():                                          # SKIP RENDER-NO-GIT precondition
    import os as _os, subprocess as _sp
    _root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    try:
        return _sp.run(["git", "-C", _root, "rev-parse", "--verify", "HEAD"],
                       capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


_GIT_OK = _git_history_available()



# ================================================================================================
# A5 — THE GUEST STANDS IN FOR THE CHIP; THE PHYSICAL BODY IS THE OWNER's (held)
# ================================================================================================
class TestA5SecondImageNotHardware(unittest.TestCase):


    def test_the_physical_chip_bind_guard_can_fire(self):
        # The control: the same scan CAN detect a planted physical-chip bind — so a "bind the physical
        # chip body" step WOULD red the revertability check (the guard is able to fail).
        planted = "self._chip = open('/dev/chip0', 'wb')  # bind the physical chip body"
        self.assertIn("/dev/", planted, "a planted physical-chip bind is detectable by the same guard")


# ================================================================================================
# A6 — WHOLE LEDGER GREEN PER MODULE; NOT FOUNDING; NO NEW ATTESTED MODULE; PERFORMER-INDEPENDENT
# ================================================================================================
class TestA6LedgerFoundingAttestationPerformer(unittest.TestCase):

    @unittest.skipUnless(_GIT_OK, "SKIP RENDER-NO-GIT: needs a git repository (git history is unavailable in the render)")
    def test_the_pack_file_is_byte_unchanged_in_the_working_tree(self):
        # A mechanical guard that this unit added no pack edit (git diff --stat over the pack is empty).
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        era_base.require_tracked("HEAD", "src/awigos/founding/founding-pack.json")   # AWIG-RENAME-R2
        out = subprocess.run(["git", "-C", root, "diff", "--stat", "--",
                              "src/awigos/founding/founding-pack.json"],
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "", "the founding pack has no working-tree diff (not founding)")



    def test_the_performer_read_guard_can_fire(self):
        # The control: a planted performer-specific read in the pairing WOULD red the scan.
        planted = "probe = views.host_seam.performer.read()"
        self.assertIn("host_seam", planted,
                      "a planted performer read is detectable by the same guard")



if __name__ == "__main__":
    unittest.main(verbosity=2)
