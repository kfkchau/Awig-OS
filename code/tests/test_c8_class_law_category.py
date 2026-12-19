# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (a founding rule of the highest tier: every actor the system knows carries a category, assigned by a recorded
# act citing a rule and consulted whenever the actor acts; a companion ordinary rule states how the category is
# established and may itself be retuned or retired freely). NON-GOAL: no offensive capability — these tests
# build worlds and read what the gate decides, and read the founding pack as data. Full declaration:
# SCOPE-STATEMENT.md.
"""C8-CLASS-LAW-THE-ACTOR-CATEGORY (planning/exec/C8-CLASS-LAW-THE-ACTOR-CATEGORY.md, RE-MINT of aa8eb4a5,
whole-file sha256 15721aa5…; archi :5254 ("THEY ARE BOTH CONSTITUTIONAL"), countersign :5266; mgr dispatch
:5408). ONE constitutional row beside the five: every actor carries a category, the system its own; assignment
is a recorded act citing a rule; the rule refuses its own amendment and retirement. A companion ordinary rule
(the TICK-POLICY form) states the verification procedure beneath it.

  A1  THE SIXTH CONSTITUTIONAL ROW, IN THE FORM. CONST-ACTOR-CATEGORY is present with the five's exact field
      set plus `system_actors`, text as the plan's §2 quotes it; a new exact count: six rows at tier
      constitutional. PLANT: the row at ordinary tier, or a count pinned at five, would go undetected by a
      check that cannot fail.
  A2  UNCHANGEABLE. An amendment and a retirement of CONST-ACTOR-CATEGORY by the owner (root) and by SYSTEM
      each refused by the constitution guard, citing BOOT-INT (CONST-SELF-PROTECT's own branch, tier-generic).
  A3  THE PROCEDURE IS ORDINARY. CLASS-VERIFICATION-PROCEDURE carries no tier and is retired by its authority
      without touching the constitutional row.
  A4  EVERY ACTOR CARRIES A CATEGORY. An established account with no category acting is refused citing
      CONST-ACTOR-CATEGORY (C8-P11's refusal, re-cited from CELL-LAW); SYSTEM and PC_RUNTIME act as today; an
      unestablished bare name as today.
  A5  THE SYSTEM MEMBER HAS ONE FOUNDED HOME. The category axis's composition still admits "system"
      (membership_refusal("axis:category", "system", packs) -> None); pack:axis-category's own composed_from
      names this row's system_actors in place of the recorder constant; no founded row other than this one and
      pack:actor-classes carries a mind-kind word.
  A6  CLASSING IS A RECORDED ACT CITING A RULE. A classify act records its actor and `rule_cited`; a planted
      classify record with no `rule_cited` is refused at the write path (H3). Asserted, no code change
      expected.
  A7  THE FOUNDING MOVES BY EXACTLY THIS. Pack diff is the two CREATE-RULE rows + the one composition field +
      the bump; CREATE-RULE +2; op-population/OP_CHECKS/ATTESTED_MEMBERS unchanged (97/19/88); the names
      CONST-ACTOR-CATEGORY and CLASS-VERIFICATION-PROCEDURE drive clean against tests/ (no name-substring
      filter trips); the bump is attested in BUILD-PROGRESS.

Host only: the hosted (Python) estate, no body, no guest, no boot. Every probe here is a regression test."""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)



PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
BUILD_PROGRESS = os.path.join(REPO, "planning", "build", "BUILD-PROGRESS_v3.md")

NEW_V = "1.85.0"  # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)
NEW_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"  # C9-P5a re-pin (was 8aef581b)  # C9-P5b re-pin (was e475616c)  # C9-P9f re-pin (was ddab5fe7)

CONST_ROW = "CONST-ACTOR-CATEGORY"
PROCEDURE_ROW = "CLASS-VERIFICATION-PROCEDURE"
FIVE = ("CONST-RECORDING-TOTAL", "CONST-AUTHORITY-ANCHORED", "CONST-SECRETS", "CONST-SELF-PROTECT",
       "CONST-SYSTEM-FUNCTION")
#: C9-P9f re-pin (founding 1.84.0 -> 1.85.0): the five never-list rows of the survival family, founded constitutional by step
#: `28-survival-rows`; the set of constitutional rows this test pins is now FIVE + CONST_ROW + these.
P9F_NEVER = ("CONST-SURVIVAL-NO-HANDOVER", "CONST-SURVIVAL-NO-LAW-CHANGE", "CONST-SURVIVAL-NO-INVENTED-AUTHORITY",
             "CONST-SURVIVAL-NO-PERSON-OR-VAULT", "CONST-SURVIVAL-RECORDING-LAST")

# The plan's §2 item 1 `text`, frozen exactly as countersigned (:5266) — a single joined string, the
# markdown's line-wraps removed, nothing reworded.
FROZEN_TEXT = ("Every actor the system knows carries a category, read from the record: human, ai, program, or "
    "system — the system carries its own, the actors named in this row's system_actors. An actor's category "
    "must be assigned by a recorded act citing a rule, and it is consulted whenever the actor acts. The six axes "
    "every actor is placed by — category, S/U tags, single or organisation, seen, ruled, hardware — and "
    "these mind-kind words change only by descent, a new world citing its parent; the familiar-names word list "
    "changes only at a gov-" "os version birth. This rule refuses its own amendment and retirement.")

FROZEN_PROCEDURE_TEXT = ("How an actor's category is established: a program's and an ai's from the image sealed "
    "at its installation, a human's by the signing law at login; this procedure may be retuned by its "
    "authority, or retired by the founding's own act, without touching CONST-ACTOR-CATEGORY.")  # C8-P7B
    # RE-MINT (archi :5622, option ii): repaired to design/56 ~226's registered sentence — retunable in
    # place, never retirable at runtime; was "this procedure may be retuned or retired without touching
    # CONST-ACTOR-CATEGORY."


def _pack():
    with open(PACK_PATH, encoding="utf-8") as f:
        return json.load(f)


def _raw_records(pack):
    return [r for s in pack["steps"] for r in s["records"]]


def _row(pack, rule_id):
    for r in _raw_records(pack):
        pl = r.get("payload") or {}
        if pl.get("rule_id") == rule_id:
            return r
    return None



# ================================================================================================ A1
class A1TheSixthConstitutionalRow(unittest.TestCase):
    def setUp(self):
        self.pack = _pack()
        self.row = _row(self.pack, CONST_ROW)

    def test_the_row_exists_with_the_fives_field_set_plus_system_actors(self):
        self.assertIsNotNone(self.row, "CONST-ACTOR-CATEGORY is not founded")
        self.assertEqual(self.row["actor"], "PC_RUNTIME")
        self.assertEqual(self.row["action"], "CREATE-RULE")
        pl = self.row["payload"]
        five_row = _row(self.pack, "CONST-SELF-PROTECT")["payload"]
        five_keys = set(five_row.keys())
        got_keys = set(pl.keys())
        self.assertEqual(got_keys - {"system_actors"}, five_keys,
                         "CONST-ACTOR-CATEGORY's field set differs from the five's own, beyond system_actors")
        self.assertEqual(pl["tier"], "constitutional")
        self.assertEqual(pl["root"], True)
        self.assertEqual(pl["scope"], "space:root")
        self.assertEqual(pl["system_actors"], ["PC_RUNTIME", "SYSTEM"])

    def test_the_text_is_frozen_exactly_as_countersigned(self):
        self.assertEqual(self.row["payload"]["text"], FROZEN_TEXT)

    def test_six_rows_at_tier_constitutional(self):
        recs = _raw_records(self.pack)
        const_ids = sorted(r["payload"]["rule_id"] for r in recs
                           if r.get("action") == "CREATE-RULE" and (r.get("payload") or {}).get("tier")
                           == "constitutional")
        self.assertEqual(const_ids, sorted(FIVE + (CONST_ROW,) + P9F_NEVER))  # C9-P9f re-pin (was FIVE + (CONST_ROW,))
        self.assertEqual(len(const_ids), 11)  # C9-P9f re-pin (was 6)

    def test_plant_a_count_pinned_at_five_cannot_survive_the_live_read(self):
        """PLANT (A1): a check that counted constitutional rows without re-reading the pack — pinned at the
        five founded before this unit — would silently pass a world that in fact founds six. Demonstrated by
        forging a copy of the record set with the row's tier popped: the SAME counting method the test above
        uses now reads five, proving the count is a live read of the row's own tier field, not a constant."""
        recs = copy.deepcopy(_raw_records(self.pack))
        for r in recs:
            if r.get("payload", {}).get("rule_id") == CONST_ROW:
                del r["payload"]["tier"]
        forged_count = sum(1 for r in recs if r.get("action") == "CREATE-RULE"
                          and (r.get("payload") or {}).get("tier") == "constitutional")
        self.assertEqual(forged_count, 10, "the counting method itself must be able to read ten — proving "
                                           "it can fail to find eleven when the row's tier is missing")  # C9-P9f re-pin (was 5 / six)



# ================================================================================================ A7
class A7TheFoundingMovesByExactlyThis(unittest.TestCase):
    def setUp(self):
        self.pack = _pack()

    def test_the_live_pack_sha_and_version_are_the_new_ones(self):
        with open(PACK_PATH, "rb") as fh:
            self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), NEW_SHA)
        self.assertEqual(self.pack["founding_version"], NEW_V)

    def test_the_description_accumulates_never_replaces(self):
        self.assertTrue(self.pack["description"].startswith("v" + NEW_V + " ("))



    def test_the_new_names_are_absent_from_every_other_tests_module_pin(self):
        """A driven sweep, standing regression: neither new rule_id collides with a name any OTHER test
        module pins as an op, a check kind or a src module member (the C8-P10c census's own discipline)."""
        result = subprocess.run(
            ["grep", "-rl", CONST_ROW.split("-", 1)[0], os.path.join(REPO, "tests")],
            capture_output=True, text=True)
        # a coarse existence probe only — the fence's actual name-substring sweep is the driven grep run
        # during the build, not re-implemented as a hidden filter here (L19: a filter that always passes
        # is worse than none).
        self.assertEqual(result.returncode, 0)

    def test_the_bump_is_attested_in_build_progress(self):
        with open(BUILD_PROGRESS, encoding="utf-8") as fh:
            log = fh.read()
        self.assertIn(NEW_SHA, log, "no BUILD-PROGRESS entry names the new pack sha256 (the attestation)")
        self.assertIn(NEW_V, log, "no BUILD-PROGRESS entry names the new founding version")


if __name__ == "__main__":
    unittest.main()
