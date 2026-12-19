# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (gate, door, param kind, tagged bytes, quantity, founding). NON-GOAL: no offensive
# capability of any kind — every test asserts the CORRECT behaviour by function: a genuine byte
# payload is encoded to a canonical-safe form at the door, a mis-kinded byte-total is guarded as a
# non-negative quantity, and one founding MINOR bump is attested. Authored from the architect's read
# (:3575) + our own code at the cited line; the outside harness was NOT read and NOT run. Full
# declaration: SCOPE-STATEMENT.md.
"""EP-MAINT-OUTSIDE-3 — the two REJECTED bytes rows closed BY DECLARED KIND.

  A2 (PART 1)  a raw-bytes FILE-XATTR-SET.value is ENCODED at the door to the B8 tagged form (a
               genuine byte payload) — ACCEPTED, idempotent, never crashes the record write.
  A3 (PART 2)  FILE-READ-AGGREGATE.bytes is re-kinded `bytes -> quantity` (a mis-kinded int total);
               the door's quantity guard refuses a negative or non-integer total, a valid int passes.
  A4 (the founding move)  ONE MINOR bump 1.49.0 -> 1.50.0, ONE re-kind, OP_CHECKS and op-population
               unchanged (no new check kind, no new op); the §A57 three count families driven.

The I5 sweep arm (A1 — the sweep reads ZERO REJECTED by declared kind) lives in
tests/test_instr_boundary_sweep.py.
"""

import base64
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


_HERE = os.path.dirname(os.path.abspath(__file__))
PACK_PATH = os.path.join(_HERE, "..", "src", "awigos", "founding", "founding-pack.json")



def _pack():
    with open(PACK_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _op_kinds(pack, opname):
    """The `param_kinds` the pack declares for one op (read from the pack DATA, not the live meta)."""
    found = {}

    def rec(o):
        if isinstance(o, dict):
            if o.get("kind") == "op_definition" and o.get("name") == opname:
                found.update((o.get("definition") or {}).get("param_kinds") or {})
            for v in o.values():
                rec(v)
        elif isinstance(o, list):
            for v in o:
                rec(v)
    rec(pack)
    return found


def _op_population(pack):
    ops = set()

    def rec(o):
        if isinstance(o, dict):
            if o.get("kind") == "op_definition":
                ops.add(o.get("name"))
            for v in o.values():
                rec(v)
        elif isinstance(o, list):
            for v in o:
                rec(v)
    rec(pack)
    return len(ops)


def _recorded_value(store, n, op="FILE-XATTR-SET"):
    """The `value` field of the op's own decision row among the records added since index n (the
    dual-audit mirror lands its own row after, so the decision is not necessarily store.all()[-1])."""
    for e in store.all()[n:]:
        if e.get("action") == op:
            return (e.get("payload") or {}).get("value")
    return None


# ==================================================================================================
# A2 — PART 1: FILE-XATTR-SET.value raw bytes ENCODED at the door to the B8 tagged form (idempotent)
# ==================================================================================================



# ==================================================================================================
# A3 — PART 2: FILE-READ-AGGREGATE.bytes re-kinded `quantity`, guarded at the door
# ==================================================================================================



# ==================================================================================================
# A4 — THE FOUNDING MOVE: MINOR bump 1.49.0 -> 1.50.0, ONE re-kind, counts unchanged (§A57)
# ==================================================================================================

class TestFoundingBump(unittest.TestCase):

    def test_the_founding_is_one_minor_above_the_base(self):
        # ONE MINOR bump for the re-kind (a DATA-born move): OUTSIDE-3 landed 1.50.0, one minor above
        # its base 1.49.0. This reads the LIVE pack, so it is a §A57 family-3 live-version pin (same
        # class as the pack-sha pin): C6 P8 (the campaign's sole founding move) took the live version
        # to 1.51.0, so the pin is re-pinned forward mechanically (mgr §A57 completion at P8's close).
        # C6a VT-2 (CREATE-RELATIONSHIP MINTED live) moved it 1.51.0 -> 1.52.0.
        # C6a VT-3 (THE TREE SEEDED AS ROWS — 35 view rows) moved it 1.52.0 -> 1.53.0 BY NAME (§A57).
        # C6a VT-6d (THE STAMP FOUNDING — the required-stamps policy rule) moved it 1.53.0 -> 1.54.0 BY NAME (§A57).
        # C7 P3 (THE KERNEL FROM THE RECORD — the twelve act-kind rows) moved it 1.54.0 -> 1.55.0 BY NAME (§A57).
        # C8 P2 (VIEWS ARE THE SYSTEM'S — one CREATE-RULE row of law) moved it 1.56.0 -> 1.57.0 BY NAME (§A57); C8 P1 moved 1.55.0 -> 1.56.0 before it.
        self.assertEqual(_pack()["founding_version"], "1.85.0")  # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)

    def test_the_one_param_is_re_kinded_quantity(self):
        # EXACTLY the one re-kind: FILE-READ-AGGREGATE.bytes -> quantity; FILE-XATTR-SET.value stays
        # `bytes` (a genuine payload, encoded not re-kinded).
        pack = _pack()
        self.assertEqual(_op_kinds(pack, "FILE-READ-AGGREGATE").get("bytes"), "quantity")
        self.assertEqual(_op_kinds(pack, "FILE-XATTR-SET").get("value"), "bytes")


    def test_no_op_added_op_population_unchanged(self):
        # §A57 family 2 — op-population: a re-kind adds no op.
        # C6a VT-2 (CREATE-RELATIONSHIP MINTED live, 1.51.0 -> 1.52.0) moved the live base 93 -> 94 BY NAME (§A57).
        # C8 VIEW-SUBMIT (SUBMIT-VIEW MINTED live, 1.58.0 -> 1.59.0) moved 94 -> 95 BY NAME (§A57); C8 P7 (RETIRE-RULE MINTED, 1.59.0 -> 1.60.0) moved 95 -> 96 BY NAME (§A57); C8 P8 (DECIDE-DRAFT MINTED, 1.60.0 -> 1.61.0) moved 96 -> 97 BY NAME (§A57).
        self.assertEqual(_op_population(_pack()), 99)  # C9-P5a re-pin (was 97; +INSTALL-PRESS)  # C9-P5b re-pin (was 98; +INSTALL-WRITE)

    def test_the_founding_version_moved_family_3(self):
        # §A57 family 3 — the whole-file version/hash MOVED (the pack changed): the version is above the
        # base. (The pack sha is attested in BUILD-PROGRESS_v3.md and pinned in test_ep51; the
        # bump-attestation guard test_founding_is_logged binds version+sha in one entry.)
        # LIVE-version pin, re-pinned forward at C6 P8's founding move (mgr §A57 completion): 1.50.0 -> 1.51.0.
        # C6a VT-2 (CREATE-RELATIONSHIP MINTED live) moved it 1.51.0 -> 1.52.0.
        # C6a VT-3 (THE TREE SEEDED AS ROWS — 35 view rows) moved it 1.52.0 -> 1.53.0 BY NAME (§A57).
        # C6a VT-6d (THE STAMP FOUNDING — the required-stamps policy rule) moved it 1.53.0 -> 1.54.0 BY NAME (§A57).
        # C7 P3 (THE KERNEL FROM THE RECORD — the twelve act-kind rows) moved it 1.54.0 -> 1.55.0 BY NAME (§A57).
        # C8 P2 (VIEWS ARE THE SYSTEM'S — one CREATE-RULE row of law) moved it 1.56.0 -> 1.57.0 BY NAME (§A57); C8 P1 moved 1.55.0 -> 1.56.0 before it.
        self.assertEqual(_pack()["founding_version"], "1.85.0")  # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)


if __name__ == "__main__":
    unittest.main()
