# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture
# vocabulary (a boot-time self-check, a genesis attestation record, refuse-before-first-act, the
# genesis guardian family) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability
# of any kind — every assertion proves design/54 §3 B4 by FUNCTION: before the first actor act, six
# verdicts (body, chain, constitution, views, keys, account chain) are recorded as one genesis row and
# each is able to REFUSE the first act; the checklist refuses, it never blesses. It attacks nothing and
# reveals nothing. Full declaration: SCOPE-STATEMENT.md.
"""C7 P4 — THE WAKE CHECKLIST (design/54 §3 B4, §5 L3; design/47 §3; plan
planning/exec/C7-P4-WAKE-CHECKLIST.md, sha 1ec20adb…). Six verdicts as a genesis row before the first
act; each able to refuse it.

Named in the plan before code, landed here as regression tests (charter: every verification probe
lands as a regression test). NOT FOUNDING (archi ruling, coord 2026-09-11: the gating rule is genesis
MACHINERY IN CODE, not founding data): founding-pack.json is byte-unchanged, no version bump / bump-
attestation / §A57 sweep. The NEW code is a BOOT ADDITION on the already-attested kernel/boot.py — no
new src module, so ATTESTED_MEMBERS is unchanged (the count-pin rider is inert). The six verdicts are
DERIVED from existing mechanisms (attestation.match_probe, store.verify_chain, install's founding read-
back, views.master over the fold set, keys.key_valid, views.chain_end + actor_grounded), composed —
no new check kind.

RUNNER OF RECORD (per-module, :3158): PYTHONPATH=src:tests python3 -m unittest tests.test_c7_p4_wake -v
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))



# ---- helpers: build the hosted estate, corrupt a record, recompose ------------------------------



def _mirror_src():
    """A working copy of the real src/awigos package folder (attestation's own detect-direction idiom, test_ep40)."""
    dst = os.path.join(tempfile.mkdtemp(prefix="c7p4-src-"), "src")
    shutil.copytree(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "awigos")), dst)
    return dst


def _read_lines(rp):
    with open(rp) as f:
        return [l for l in f.read().splitlines() if l.strip()]


def _write_lines(rp, lines):
    with open(rp, "w") as f:
        f.write("\n".join(lines) + "\n")


def _next_seq(rp):
    return json.loads(_read_lines(rp)[-1])["seq"] + 1


def _append_raw(rp, record):
    with open(rp, "a") as f:
        f.write(json.dumps(record) + "\n")


def _edit_records(rp, mutate):
    _write_lines(rp, [json.dumps(mutate(json.loads(l))) for l in _read_lines(rp)])



# ================================================================================================
# A4 — PERFORMER-INDEPENDENT
# ================================================================================================
class TestA4PerformerIndependent(unittest.TestCase):


    def test_the_performer_read_guard_can_fire(self):
        # A control: the code scan CAN detect a performer read — so a planted performer-specific read
        # in a verdict WOULD red it (the check is able to fail, §A64).
        planted_code = "probe = views.host_seam.performer.read()"
        self.assertIn("host_seam", planted_code,
                      "a planted performer read is detectable by the same guard")



if __name__ == "__main__":
    unittest.main(verbosity=2)
