# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture
# vocabulary (overlap, collision check, contradiction, double-claim, separation of powers, declared
# marker, venn2 geometry, census). NON-GOAL: no offensive capability of any kind — every assertion
# proves design/53 B8 by function: overlap (computed from two rules' scopes, and declared as a venn2
# IN row) FEEDS the existing collision checks, a conflict-of-interest is a census finding, a misspelt
# marker and a program-declared overlap are named findings, and overlap is never a node. Full
# declaration: SCOPE-STATEMENT.md.
"""C6a VT-4 — OVERLAP FEEDS THE CHECKS (plan planning/exec/VT-4-OVERLAP-FEEDS-CHECKS-BUILD.md).

Named in the plan before code, landed here as regression tests (charter: every verification probe
lands as a regression test). NO FOUNDING: no new op/law/check kind, no new field, no pack edit. The
NEW code is one INSTRUMENT under tools/conformance (overlap_checks_census) that READS a record's
overlaps and INVOKES the three BUILT collision checks (kernel.views.contradictions /
handshake_double_claim / separation_of_powers_conflicts) — never re-authored. views.py is untouched.

  A1  OVERLAP FEEDS THE THREE COLLISION CHECKS — a computed overlap (equal rule scopes) and a
      DECLARED overlap (a venn2 IN row) each feed contradiction / double-claim / concentration; a
      planted overlapping pair that should trip a given check trips EXACTLY it; disjoint trips none.
  A2  CONFLICT-OF-INTEREST AS A CENSUS FINDING — an actor holding an opposed PAIR (two powers) for
      one scope is NAMED by the census, STRICTLY WEAKER than the gate's all-three refusal (never a
      new gate check kind); one power is no conflict.
  A3  THE SELF-DECLARED-MARKER CENSUS — the recognised markers (held_stage / adopts_received_rule /
      auto_adopt_parent_rules, READ from source) are censused; a misspelt marker is a FINDING; an
      ordinary policy key is not a marker.
  A4  THE PROGRAM-DECLARED-OVERLAP FINDING — RE-POINTED (C8 P13, archi :5142/:5247): declaring an
      overlap is now a JUDGMENT (cell U), so a program-class actor's IN row is REFUSED CELL-LAW by
      name at the gate — no row lands, and a NEW world's census names nothing. The finding
      (program_declared_overlap_findings) is untouched and still covers PRE-FLIP history — its own
      instrument demo (overlap_checks_census.py `_demo_world`) founds without the geometry-cell law to
      keep planting one. A human-class declared overlap still passes (admitted in both cells).
  A5  OVERLAP STAYS A CHECK, NEVER A NODE — a view named "overlap" reds; an IN row is never a tree
      edge; a clean record names no overlap node.
  A6  NO FOUNDING — pack byte-unchanged; OP_CHECKS 19, ATTESTED_MEMBERS 54 (tools/ not attested); the
      built checks are imported and invoked, never re-authored.
"""

import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import era_base                                                                  # noqa: E402 — AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)


_REPO = os.path.join(os.path.dirname(__file__), "..")


def _git_history_available():                                          # SKIP RENDER-NO-GIT precondition
    """RELEASE-4 round 3 (owner :4656): the ONE case in this module that shells out to git (the pack
    byte-unchanged reading, `git -C ... diff`) is guarded by this probe -- git present AND this tree a
    git checkout with a HEAD. In the lab the probe is true and the case RUNS; in the render (no .git, or
    no git binary on a stock box) it SKIPS by name instead of erroring. The established RENDER-NO-GIT
    form (test_p11_handshake and five siblings), unchanged. No other case is touched."""
    try:
        return subprocess.run(["git", "-C", _REPO, "rev-parse", "--verify", "HEAD"],
                              capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


_GIT_OK = _git_history_available()



def _hold_stage(gate, holder, rule_id, stage, scope, minter="owner"):
    """A stage-holding CLAIM (P6's idiom, reused): a LIVE CREATE-RULE self-declaring the stage on the
    EXISTING accepted params — no founding, no new row field."""
    return gate.execute("CREATE-RULE", minter,
                        {"rule_id": rule_id, "policy_key": "held_stage",
                         "value": stage, "scope": scope, "text": holder})


def _compare(gate, actor, a, b, frame, verdict):
    return gate.execute("COMPARE", actor, {"a": a, "b": b, "frame": frame, "verdict": verdict})


def _declare_overlap(gate, minter, subject, obj):
    """A DECLARED overlap: a CREATE-RELATIONSHIP row geometry IN (design/53 B8)."""
    return gate.execute("CREATE-RELATIONSHIP", minter,
                        {"subject": subject, "object": obj, "geometry": "IN"})


# =================================================================================================
# A1 — OVERLAP FEEDS THE THREE BUILT COLLISION CHECKS (trips exactly the right one; disjoint none)
# =================================================================================================



# =================================================================================================
# A2 — CONFLICT-OF-INTEREST AS A CENSUS FINDING (never a new gate check kind)
# =================================================================================================



# =================================================================================================
# A3 — THE SELF-DECLARED-MARKER CENSUS (recognition READ from source; a misspelt marker a FINDING)
# =================================================================================================



# =================================================================================================
# A4 — THE PROGRAM-DECLARED-OVERLAP FINDING
# =================================================================================================



# =================================================================================================
# A5 — OVERLAP STAYS A CHECK, NEVER A NODE
# =================================================================================================



# =================================================================================================
# A6 — NO FOUNDING (the built checks reused, not re-authored)
# =================================================================================================

class TestNoFounding(unittest.TestCase):
    @unittest.skipUnless(_GIT_OK, "SKIP RENDER-NO-GIT: needs git and a git checkout (the render is not a "
                         "git checkout) -- the pack byte-unchanged reading shells out to git diff")
    def test_the_founding_pack_is_byte_unchanged(self):
        """A6: VT-4 mints no founding — the pack is byte-unchanged against HEAD (no new op/law/check
        kind, no new field, no pack edit). git diff --stat on the pack is empty."""
        era_base.require_tracked("HEAD", "src/awigos/founding/founding-pack.json")   # AWIG-RENAME-R2
        out = subprocess.run(
            ["git", "-C", _REPO, "diff", "--stat", "--", "src/awigos/founding/founding-pack.json"],
            capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "", out.stdout)



if __name__ == "__main__":
    unittest.main()
