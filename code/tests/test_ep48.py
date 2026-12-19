"""EP-48 — SOCKET-GRANTS (host-modelled): the box's wire as governed, rule-citing decisions.

Named in planning/exec/EP-48-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves design/51 N1/N2 for
the HOST-MODELLED half: the six socket acts are recorded DECISIONs citing NET-LAW-GRANT; the
live socket table is a fold (T-CACHE-KILL); the connection shadow retires INTO that fold on
proof (:2646); per-packet traffic is never a record; the wire and the channel are two names;
the syscall-ops map is amended founding data; the founding move is MINOR and bump-attested. NO
real socket is opened on the host — the wire is a modelled table (the guest-real half is
EP-48G). No op is registered in code; the six ops enter as founding data (founding-pack.json
steps 05o-net-laws / 07b-syscall-ops-amendment / 08n-socket-ops).

Every acceptance carries its RED WORLD (§4), produced THROUGH the instrument (§A42): a control
that cannot red is the defect (§A64).
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # C8-P3e: the tests/ helpers resolve

REPO = os.path.join(os.path.dirname(__file__), "..")
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

SIX_OPS = ("SOCKET-OPEN", "SOCKET-BIND", "SOCKET-LISTEN",
           "SOCKET-CONNECT", "SOCKET-ACCEPT", "SOCKET-CLOSE")



# =============================================================================================
# A1 — T-SOCKET-DECISION-RECORDED (+ RW-STRIPPED-GRANT, the able-to-fail plant)
# =============================================================================================



# =============================================================================================
# A2 — T-SOCKET-TABLE-DERIVED (T-CACHE-KILL) + RW-STORED-COPY
# =============================================================================================



# =============================================================================================
# A3 — T-SHADOW-RETIRED-INTO-VIEW (the churn battery; diff-empty; both directions; permit)
# =============================================================================================

def _conn_diff(fold_states, box_states):
    """The connection diff, the shape shadow.py's tracks reads: missing (box has, record lacks),
    extra (record has, box lacks), differing (both have, states disagree)."""
    missing = sorted(k for k in box_states if k not in fold_states)
    extra = sorted(k for k in fold_states if k not in box_states)
    differing = sorted(k for k in fold_states
                       if k in box_states and fold_states[k] != box_states[k])
    return missing, extra, differing



# =============================================================================================
# A4 — T-NO-PACKET-ROWS (a census under load: STREAM appends nothing) + RW-PACKET-ROW
# =============================================================================================



# =============================================================================================
# A5 — T-WIRE-NOT-CHANNEL (the two names disjoint in the record, both directions) + RW
# =============================================================================================



# =============================================================================================
# A6 — T-SYSCALL-MAP-AMENDED (+ RW-NO-MOVE / RW-WIRE-IS-CHANNEL)
# =============================================================================================



# =============================================================================================
# A7 — T-FOUNDING-BUMP-ATTESTED (MINOR; version + pack sha in one log entry) + RW-MAJOR
# =============================================================================================

class TestFoundingBumpAttested(unittest.TestCase):
    def test_the_founding_version_is_at_or_beyond_the_EP48_era_and_the_bump_is_attested(self):
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        # ERA-PINNED (mgr, board :3300 folded from EP-49C's stop / :3336): this was a LIVE literal
        # `assertEqual(facts["version"], "1.42.0")` that EVERY founding mover hand-edited
        # (1.40.0 -> 1.41.0 -> 1.42.0 ...) — the exact class the era-pin idiom exists to end, a test
        # that reddens because the constitution GREW, indistinguishable from one that reddens because
        # its subject moved. Floored at the EP-48 era (1.40.0, when this test was written); a later
        # founding mover advances the constitution WITHOUT touching this line, and the method name no
        # longer carries a version. The load-bearing assertion is that the move is attested in ONE entry.
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 40, 0),
                                "the founding is at or beyond the EP-48 era (1.40.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved and no single BUILD-PROGRESS entry names "
                        "both the version and the pack sha256 (the required ledger duty, :1178)")



# =============================================================================================
# RW-POSIX-AS-LAW — the grant is authority (who-may-open-what-to-where), not the POSIX call
# =============================================================================================

class TestGrantIsAuthorityNotPosix(unittest.TestCase):
    def test_net_law_grant_states_authority_not_socket_call_semantics(self):
        """RW-POSIX-AS-LAW (§4 / stop-f): the grant/op checks state WHO may open WHAT to WHERE, not
        what listen(2) DOES. Proven structurally: the checks are authority checks (require_prior over
        the opener/socket, value_domain over the family) — nothing that re-states an API's behaviour."""
        with open(PACK_PATH, "rb") as fh:
            recs = [r for step in json.loads(fh.read())["steps"] for r in step["records"]]
        law = next(r for r in recs if r.get("action") == "CREATE-RULE"
                   and (r.get("payload") or {}).get("rule_id") == "NET-LAW-GRANT")
        text = law["payload"]["text"].lower()
        self.assertIn("who may open what", text)                    # authority, named in the law
        # the six ops' checks are authority preconditions, never a POSIX-behaviour re-statement:
        for r in recs:
            if r.get("action") == "CREATE-OP" and r["payload"]["name"] in SIX_OPS:
                for c in r["payload"]["definition"].get("checks", []):
                    self.assertIn(c["check"], ("require_prior", "value_domain"))


if __name__ == "__main__":
    unittest.main()
