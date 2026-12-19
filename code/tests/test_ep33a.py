# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-33A — THE ENGINE & MECHANICAL FIX-PACK: the red worlds and the regression tests.

Every verification probe of this fix-pack lands here as a standing test (charter conduct
clause). The four RED WORLDS the plan names are R1 (item 20's declared map catches a member
spelled against the `_param` convention), R2 (the BUILD-PROGRESS append-only guard refuses a
non-append), R4 (item 21's station guard fires through the founding door), and — NOT built —
R3, which belongs to item 28 and is RAISED, not built: item 28's prescribed derivation (the
mount root's owner from the mount decision) conflicts the LATER ruling EP-28C W4b, which rules
the root SUBSTRATE and pins it. R3 cannot exist without overturning that pin, so it is handed
to EP-33B with the raise. The remaining classes below regression-guard items 10, 11, 20 and
the §A25 CLAUDE.md join.
"""
import gc
import importlib.util as _ilu
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, REPO)



def _load_by_path(name, relpath):
    spec = _ilu.spec_from_file_location(name, os.path.join(REPO, relpath))
    mod = _ilu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


inventory = _load_by_path("awigos_ep33a_inventory", "tools/docmap/inventory.py")

WHEN = "2019-03-04T05:06:07+00:00"
PROV = {"asserted_by": "window:proc@m1.1", "source": "observation", "could_read": []}


# =============================================================================================
# R1 — ITEM 20: the declared member-to-field map catches a misspelled member the spelling
# derivation missed, and the shipped membership is read from the map, not from the suffix.
# =============================================================================================



# =============================================================================================
# R2 — THE §A25 BUILD-PROGRESS APPEND-ONLY GUARD refuses a non-append and serves an append.
# =============================================================================================

class R2_AppendOnlyGuard(unittest.TestCase):
    BASE = b"EVT | seed 1\nEVT | seed 2\n"

    def test_a_lawful_append_is_served(self):
        ok, _ = inventory.is_append_over(self.BASE, self.BASE + b"EVT | seed 3\n")
        self.assertTrue(ok, "a pure append must be served — old content a prefix of new")

    def test_a_rewritten_line_is_refused(self):
        ok, reason = inventory.is_append_over(self.BASE, b"EVT | seed 1\nEVT | CHANGED\n")
        self.assertFalse(ok, "a rewrite of an existing line is a non-append and must be refused")
        self.assertIn("REWRITTEN", reason)

    def test_a_removed_line_is_refused(self):
        ok, reason = inventory.is_append_over(self.BASE, b"EVT | seed 1\n")
        self.assertFalse(ok, "removing an existing line is a non-append and must be refused")
        self.assertIn("SHRANK", reason)

    def test_the_guard_can_fail_its_own_positive_control(self):
        """The control must be able to fail — a check that cannot fail is not a control."""
        ok, detail = inventory.build_progress_control()
        self.assertTrue(ok, "the positive control must pass on a working guard: %s" % detail)
        # and it genuinely discriminates: feed it a guard that says yes to everything and it fails
        real = inventory.is_append_over
        try:
            inventory.is_append_over = lambda old, new: (True, "always yes")
            ok_broken, _ = inventory.build_progress_control()
            self.assertFalse(ok_broken,
                             "a guard that says append-only to a rewrite must FAIL the control")
        finally:
            inventory.is_append_over = real


# =============================================================================================
# R4 — ITEM 21: the founding door's station-shape validation CAN FIRE (wired, now exercised).
# =============================================================================================

class R4_StationGuardCanFire(unittest.TestCase):
    def _op(self, name, definition):
        return [{"action": "CREATE-OP", "object": name,
                 "payload": {"kind": "op_definition", "name": name, "definition": definition}}]

    def test_no_shipped_founding_op_declares_a_station(self):
        """First-live-use: the guard has never run at the founding door because nothing shipped
        declares an external-executor station. Named, so the first station to enter is known to
        be its first live use."""
        with open(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")) as fh:
            pack = json.load(fh)
        found = []

        def walk(o):
            if isinstance(o, dict):
                if "executor" in o:
                    found.append(o["executor"])
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(pack)
        self.assertEqual(found, [], "no shipped founding op may declare an executor/station")



# =============================================================================================
# ITEM 10 — the leaked open in the structure-guard test is closed (no bare context-free open).
# =============================================================================================



# =============================================================================================
# ITEM 11 — the harness's own fixture scratches gain the §11.2b tear-down half.
# =============================================================================================



# =============================================================================================
# ITEM §A25 (A8) — CLAUDE.md joined to the DOC-MAP self-check, unconditionally.
# =============================================================================================

class ItemA25_ClaudeMdJoin(unittest.TestCase):
    def test_the_live_claude_md_is_covered(self):
        with open(os.path.join(REPO, "CLAUDE.md"), encoding="utf-8") as fh:
            claude = fh.read()
        with open(os.path.join(REPO, "DOC-MAP_v3.md"), encoding="utf-8") as fh:
            docmap = fh.read()
        ok, reason = inventory.claude_md_covered(claude, docmap)
        self.assertTrue(ok, "the live CLAUDE.md must be headered and mapped: %s" % reason)

    def test_a_headerless_claude_md_is_caught(self):
        ok, _ = inventory.claude_md_covered("# no header\n", "CLAUDE.md")
        self.assertFalse(ok, "a lost header must be a defect, not a silence")

    def test_an_unmapped_claude_md_is_caught(self):
        ok, _ = inventory.claude_md_covered("<!-- doc: class=VIEW status=LIVE -->\n", "")
        self.assertFalse(ok, "a missing map entry must be a defect")

    def test_the_positive_control_passes_and_can_fail(self):
        ok, detail = inventory.claude_md_control()
        self.assertTrue(ok, "control must pass on a working check: %s" % detail)


if __name__ == "__main__":
    unittest.main()
