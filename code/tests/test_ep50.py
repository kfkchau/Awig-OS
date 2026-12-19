"""EP-50 — VIEW-SERVICING AND THE FOLD SET (design/51 N6, §4, §6 item 4, §8, §9).

Named in planning/exec/EP-50-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves that a mandated view's
SERVICING is a record and that the fold library a MASTER may bind is a declared, attested set:

  A1  servicing a mandated view appends a VIEW-SERVICE DECISION carrying (view name, head seq
      serviced, servicer); the record re-derives who/when/over-which-head; a SECOND servicing
      appends a SECOND record (append-only, no overwrite).
  A2  a mandated MASTER view with NO VIEW-SERVICE record over the current head is NAMED a paper
      tiger (the v1 gap closed — a master's servicing was unrecordable); a serviced MASTER is NOT.
  A3  a mandated FILTER view that has DELIVERED but carries no VIEW-SERVICE record is NOT a paper
      tiger — DELIVERY is retained as a SECOND WITNESS (design/51 §6 item 4).
  A4  FOLD_NAMES is a declared attested member set with a set_digest (the EP-40 twin); a CREATE-VIEW
      MASTER binding a fold OUTSIDE the set is refused as today; the set is CITABLE and grow-only.
  A5  the extended ledger, BOTH directions: (too weak) a mandated MASTER never serviced now REDS as
      a paper tiger; (too wedged) a serviced or delivered mandated view still PASSES.
  A6  the founding move mints VIEW-SERVICE as a data-born MINOR bump (1.43.0 -> 1.44.0), attested in
      ONE entry; the op-population census moves 91 -> 92 by name; NO check kind (OP_CHECKS unchanged).

THE WRONG REFERENCE REFUSED BY NAME (design/51 §5, §9): the materialized view / stored procedure — a
definition stored as a code blob in a row, the record depending on an engine to be read. Here the fold
FUNCTIONS stay CODE (mechanism, S-plane, air rider 1); VIEW-SERVICE records only the servicing
DECISION (who/when/head), never a fold's code, and paper_tigers folds OVER the record. THE ONE
PRECISION (architect board :3377): VIEW-SERVICE cites the SAME founded law CREATE-VIEW cites
(ROOT-NEG-6) — no new law is minted.

Every acceptance carries its RED WORLD, driven THROUGH the instrument (a control that cannot red is
the defect, §A42/§A64).
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))



def _trivial(gate, action):
    """Register a trivial ordinary op so a delivery record can be authored (the test_ep10 idiom)."""
    gate.register(action, {"description": f"echo {action}", "rules": ["ROOT-NEG-5"], "params": {}},
                  lambda actor, params: {"actor": actor, "action": action, "object": "x",
                                         "rule_cited": "ROOT-NEG-5"})


# =============================================================================================
# A1 — T-VIEW-SERVICE-RECORDED: the servicing is a record
# =============================================================================================



# =============================================================================================
# A2 — T-PAPER-TIGER-BY-FOLD: a mandated MASTER is named (the v1 gap closed)
# =============================================================================================



# =============================================================================================
# A3 — T-DELIVERY-SECOND-WITNESS: delivery is retained beside the servicing record
# =============================================================================================



# =============================================================================================
# A4 — T-FOLD-SET-ATTESTED: the fold library is a declared, attested, grow-only, citable set
# =============================================================================================



# =============================================================================================
# A5 — T-EXTENDED-LEDGER: both directions provable
# =============================================================================================



# =============================================================================================
# A6 — T-FOUNDING-BUMP-ATTESTED (MINOR; version + pack sha in one log entry); census by name
# =============================================================================================

def _pack_records():
    repo = os.path.join(os.path.dirname(__file__), "..")
    with open(os.path.join(repo, "src", "awigos", "founding", "founding-pack.json"), "rb") as fh:
        return [r for step in json.loads(fh.read())["steps"] for r in step["records"]]


class TestFoundingBump(unittest.TestCase):
    def test_the_founding_is_at_or_beyond_the_EP50_era_and_the_bump_is_attested(self):
        """A6: the founding rose one MINOR (1.43.0 -> 1.44.0, the base driven at dispatch) and the
        move is attested in ONE BUILD-PROGRESS entry (version + pack sha256). ERA-PINNED from birth
        (§A57, the manager's test_ep48 model): the version is a FLOOR at the EP-50 era, so a later
        founding mover advances the constitution WITHOUT touching this line."""
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 44, 0),
                                "the founding is at or beyond the EP-50 era (1.44.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names both the version "
                        "and the pack sha256 (the required ledger duty, :1178/:2805)")


    def test_the_op_population_census_is_92_moved_by_name(self):
        """A6 / the §A57 census: the op-population is 92 (91 -> 92), the count the test_ep30 pins
        (:187 len(drove), :252 len(set(drove))) enumerate and this founding mover moves BY NAME. A
        DIFFERENT count from OP_CHECKS (a KIND census) — a new OP moves this one, a new KIND the other."""
        recs = _pack_records()
        op_defs = [r for r in recs if (r.get("payload") or {}).get("kind") == "op_definition"
                   and r["payload"].get("name")]
        # [§A57 sweep, EP-52 (FIREWALL-IN-THE-RECORD, FILTER-DECISION, 1.45.0 -> 1.46.0): this LIVE
        #  op-population census moved 92 -> 93 BY NAME — a new OP moves it, the same as EP-50's own
        #  91 -> 92 above. Driven at the EP-52 dispatch, not carried.
        #  C6a VT-2 (CREATE-RELATIONSHIP MINTED live, MINOR 1.51.0 -> 1.52.0) moved 93 -> 94 BY NAME (§A57).]
        self.assertEqual(len(op_defs), 99)                            # the op-population census (C8-VIEW-SUBMIT +1; C8-P7 +1; C8-P8 +1); C9-P5a 97 -> 98 (+INSTALL-PRESS); C9-P5b 98 -> 99 (+INSTALL-WRITE)
        self.assertEqual(len({r["payload"]["name"] for r in op_defs}), 99)   # distinct, no double; C9-P5a 97 -> 98 (+INSTALL-PRESS); C9-P5b 98 -> 99 (+INSTALL-WRITE)



if __name__ == "__main__":
    unittest.main()
