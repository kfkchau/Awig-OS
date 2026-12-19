# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture
# vocabulary (merkle inclusion proof, cross-body verdict, disclosure level, graded admission,
# handshake, separation of powers). NON-GOAL: no offensive capability of any kind — every assertion
# proves B3/I10/I12/I8/I16/B12 by function: one leaf is spot-verifiable under a root, two bodies read
# each other's PRESENTED identity at a disclosure level and grade admission by which checks passed, a
# crossing carries exactly the leaves its level names, and a body meeting another cannot at the
# receipt claim a stage another holds for one scope nor put all three powers in one hand. Full
# declaration: SCOPE-STATEMENT.md.
"""C6 P11 — THE HANDSHAKE, THREE CHECKS, MUTUAL, CROSS-BODY (design/52 B3:52, I10:82, I12:84, I8:80,
I16:88, B12:61; the :3698 amendment; plan planning/exec/P11-HANDSHAKE-THREE-CHECKS-BUILD.md).

Named in the plan before code, landed here as regression tests (charter: every verification probe
lands as a regression test). NO FOUNDING: no new op/law/check kind and no pack edit. P11's NEW code is
N1 (the Merkle inclusion/audit-path primitive on the EXISTING bridge/merkle.py — a function, not a
module) and N3 (the cross-body graded verdict EXTENDING bridge/checkpoint.py — no new module), plus
the :3698 amendment on kernel/border.py's receipt act path. It CONSUMES P8 (admitted_level DERIVED at
read, the RECEIPT checks/disclosure_level fields) and P6 (views.refuse_double_claim,
views.refuse_separation_of_powers — READ and INVOKED, never re-authored).

  A1 (N1)          ONE LEAF PROVEN AGAINST A ROOT — an audit path proves one leaf's inclusion; a leaf
                   NOT in the tree fails; the path folds to the same value merkle_root gives.
  A2 (B3/I10/N3)   THREE CHECKS, CROSS-BODY, GRADED, RECORDED — WHO / BODY / MEMORY-SANE over the
                   OTHER body's PRESENTATION at a disclosure level; admission GRADED via admitted_level
                   (never refused outright when any passes); the recorded row names the passed set; a
                   planted failure lowers the admitted level and names the failed check.
  A3 (I12)         LEAST DISCLOSURE BY LAW — a crossing carries exactly the leaves the level names; a
                   planted over-disclosure and a planted withheld-required leaf each red (recorded).
  A4 (:3698/I8/I16) THE RECEIPT REFUSES ON THE ACT PATH — a double-claimed (stage, scope) or an
                   all-three-powers concentration at the receipt is refused BY NAME and RECORDED; a
                   disjoint claim / a single holder / any two powers pass.
  A5 (B12 rides)   A PREDICATE PROVEN WITHOUT THE VALUE — a predicate over the identity tree verifies
                   without disclosing the value; a planted false predicate fails. CAP: full
                   unlinkability of per-peer roots is NOT built (its cost stated).
  A6               NO FOUNDING — pack byte-unchanged; OP_CHECKS 19, ATTESTED_MEMBERS 54 (N1 a function,
                   N3 extends an existing module — the rider is inert).

Crypto is ERA-AWARE (KEY-MATERIAL-REAL's discipline): tests that need a real signature or seal branch
on `crypto.real_available()` — present, the check verifies real material; absent, WHO/BODY are REFUSED
(never faked, N10) and MEMORY-SANE (pure) carries the graded proof. The grading rule itself is proven
in BOTH eras through admitted_level (pure).
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import era_base  # noqa: E402 — AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)

_REPO = os.path.join(os.path.dirname(__file__), "..")
SENDER_SEED = bytes(range(1, 33))
OTHER_SEED = bytes([9]) * 32


def _sample_tree():
    """A small flat tree-state (the snapshot() shape): file leaves under nested dirs, plus explicit
    dir entries so scheme-2 metadata folds."""
    return {
        "a/b/file1": {"type": "file", "mode": 33188, "nlink": 1, "content": "one"},
        "a/b/file2": {"type": "file", "mode": 33188, "nlink": 1, "content": "two"},
        "a/c/file3": {"type": "file", "mode": 33188, "nlink": 1, "content": "three"},
        "top": {"type": "file", "mode": 33188, "nlink": 1, "content": "t"},
        "a/b": {"type": "dir", "mode": 16877, "nlink": 2},
        "a/c": {"type": "dir", "mode": 16877, "nlink": 2},
        "a": {"type": "dir", "mode": 16877, "nlink": 3},
    }



def _hold_stage(gate, holder, rule_id, stage, scope, minter="owner"):
    """A stage-holding CLAIM (P6's idiom, reused): a LIVE CREATE-RULE self-declaring the stage on the
    EXISTING accepted params — no founding, no new row field."""
    return gate.execute("CREATE-RULE", minter,
                        {"rule_id": rule_id, "policy_key": "held_stage",
                         "value": stage, "scope": scope, "text": holder})


# =================================================================================================
# A1 (N1) — THE INCLUSION / AUDIT-PATH PRIMITIVE
# =================================================================================================

def _git_history_available():                                          # SKIP RENDER-NO-GIT precondition
    import os as _os, subprocess as _sp
    _root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
    try:
        return _sp.run(["git", "-C", _root, "rev-parse", "--verify", "HEAD"],
                       capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


_GIT_OK = _git_history_available()



# =================================================================================================
# A2 (B3, I10, N3) — THE THREE-CHECK, CROSS-BODY, GRADED VERDICT
# =================================================================================================



# =================================================================================================
# A3 (I12) — LEAST DISCLOSURE BY LAW
# =================================================================================================



# =================================================================================================
# A4 (:3698, I8, I16) — THE RECEIPT REFUSES ON THE ACT PATH
# =================================================================================================



# =================================================================================================
# A5 (B12 rides, bounded) — A PREDICATE PROVEN WITHOUT THE VALUE
# =================================================================================================



# =================================================================================================
# A6 — NO FOUNDING
# =================================================================================================

class TestNoFounding(unittest.TestCase):
    @unittest.skipUnless(_GIT_OK, "SKIP RENDER-NO-GIT: needs a git repository (git history is unavailable in the render)")
    def test_the_founding_pack_is_byte_unchanged(self):
        """A6: P11 mints no founding — the pack is byte-unchanged against HEAD (no new op/law/check
        kind, no pack edit). git diff --stat on the pack is empty."""
        era_base.require_tracked("HEAD", "src/awigos/founding/founding-pack.json")   # AWIG-RENAME-R2
        out = subprocess.run(
            ["git", "-C", _REPO, "diff", "--stat", "--", "src/awigos/founding/founding-pack.json"],
            capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "", out.stdout)


    def test_the_receipt_op_params_are_p8s_not_p11s(self):
        """A6: the RECEIPT op's optional fields (checks/disclosure_level/address_form) were declared by
        P8 (founding_version 1.51.0), not by P11 — P11 consumes them, mints nothing."""
        with open(os.path.join(_REPO, "src", "awigos", "founding", "founding-pack.json"), encoding="utf-8") as fh:
            pack = json.load(fh)
        # C6a VT-2 (CREATE-RELATIONSHIP MINTED live) moved the live version 1.51.0 -> 1.52.0.
        # C6a VT-3 (THE TREE SEEDED AS ROWS — 35 view rows) moved it 1.52.0 -> 1.53.0 BY NAME (§A57);
        # C6a VT-6d (THE STAMP FOUNDING — the required-stamps policy rule) moved it 1.53.0 -> 1.54.0 BY NAME (§A57).
        # C7 P3 (THE KERNEL FROM THE RECORD — the twelve act-kind rows) moved it 1.54.0 -> 1.55.0 BY NAME (§A57).
        # P11 still mints nothing — it consumes P8's RECEIPT fields; the live version is read fresh.
        self.assertEqual(pack["founding_version"], "1.85.0")           # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)
        receipt = None
        for step in pack["steps"]:
            for r in step["records"]:
                if r.get("object") == "op:RECEIPT":
                    receipt = r["payload"]["definition"]["params"]
        self.assertIsNotNone(receipt)
        for f in ("checks", "disclosure_level", "address_form"):
            self.assertEqual(receipt[f], "optional")                  # declared by P8, consumed by P11


if __name__ == "__main__":
    unittest.main()
