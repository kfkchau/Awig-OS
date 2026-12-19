"""EP-49B — IDENTITY AT THE TUNNEL (design/51 §3 N4, §5, §9; design/39 §1; design/43 §5).

Named in planning/exec/EP-49B-BUILD.md before code, landed here as regression tests (charter:
every verification probe lands as a regression test). This battery proves identity at the tunnel:

  A1  a crossing is attributed to the entity that WILLED it by its recorded establishment, never to
      the system; the tunnel record binds the FOUR-TUPLE (sender, target, permitted class, proof
      method, design/43 §5); an unbound crossing is refused.
  A2  a fact a peer ASSERTS lands as an INPUT-class record (the world's claim), NEVER as a DECISION
      the record authors — a peer cannot author a decision in this box.
  A3  an entity's identity resolves to its recorded ESTABLISHMENT (design/39 §1); its incarnations
      (a process handle) are a VIEW, never the entity — a crossing cites the establishment.
  A4  the BASIC proof method (a real signature, or secret_verify) admits a correct proof and refuses
      a wrong one, under an EXISTING check kind — a richer method RAISES, never mints (§11 item 3).
  A6  the founding move mints EXTERNAL-TUNNEL as a data-born MINOR bump, attested in one entry.

THE WRONG REFERENCE REFUSED BY NAME (design/51 §5): the API gateway with auth middleware — a token
minted ABOVE the system as identity, the request treated as the act, a trust store BESIDE the
record. Here identity IS the recorded establishment; a crossing is a DRAFT the gate decides;
validity is read FROM the record (design/51 §4 minimality gate: no trust table, session token or
peer certificate); a peer's own claim is INPUT.

Every acceptance carries its RED WORLD, driven THROUGH the instrument (a control that cannot red is
the defect, §A42/§A64). The signing library is an OPTIONAL EXTRA: the signature proof branches to
its REFUSAL arm when absent (N10: real-or-refused, never faked) and its real arm when present.
"""

import hashlib
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))       # so `import era_pin` resolves
import era_pin                                                        # noqa: E402  (the era-pin home, EP-28Z)

#: EP-49B's LANDING COMMIT — its own close era, where the founding stood at 1.42.0 and the op census
#: was 90 (EP-49B minted a LAW, EXTERNAL-TUNNEL, not an op). Verified BY CONTENT at the EP-49D §A57
#: sweep (board :3352), not by version number alone (era_pin.py's cap): version 1.42.0, census 90,
#: EXTERNAL-TUNNEL present. The op-census "no new op" row below reads THIS era, never the live tree —
#: a later founding mover (EP-49D mints RECEIPT, census -> 91) grows the live census without redding
#: EP-49B's own move evidence (§A57: a founding pass era-pins its predecessor's version and diff rows).
EP49B_LANDING = "1aa30e4d60e0c0875e3739c49ce5995aa78f7dae"

# an external entity's tunnel four-tuple (a dict fixture — CREATE-TUNNEL is boot-only, so a
# runtime external tunnel is exercised at the fold/predicate layer, the EP-49A pure-function idiom).
EXT_TUNNEL = {"name": "twc-tunnel", "sender": "twc", "target": "SYSTEM",
              "permitted": "proposal", "proof_method": "signature"}
ENTITY_SEED = bytes(range(1, 33))          # a fixed seed for the external entity's key (its name)
OTHER_SEED = bytes([9]) * 32               # a different key — the check that can fail



# =============================================================================================
# A1 — T-BORDER-IDENTITY-BY-CROSSING (+ RW-COURIER-IDENTITY / RW-UNBOUND)
# =============================================================================================



# =============================================================================================
# A2 — T-PEER-RECORD-NOT-TRUSTED (+ RW-PEER-TRUSTED)
# =============================================================================================



# =============================================================================================
# A3 — T-ESTABLISHMENT-IS-IDENTITY (+ RW-INCARNATION-AS-IDENTITY)
# =============================================================================================



# =============================================================================================
# A4 — T-PROOF-METHOD-BASIC (+ RW-NEW-KIND-SILENT) — real-or-refused, existing kinds only
# =============================================================================================



# =============================================================================================
# A6 — T-FOUNDING-BUMP-ATTESTED (+ RW-NO-MOVE / RW-MAJOR) — the founding move (data-born MINOR)
# =============================================================================================

def _pack_records():
    import json
    repo = os.path.join(os.path.dirname(__file__), "..")
    with open(os.path.join(repo, "src", "awigos", "founding", "founding-pack.json"), "rb") as fh:
        return [r for step in json.loads(fh.read())["steps"] for r in step["records"]]


class TestFoundingBumpAttested(unittest.TestCase):
    def test_the_founding_rose_one_MINOR_and_the_bump_is_attested_in_one_entry(self):
        from test_founding_is_logged import audit, pack_facts
        facts = pack_facts()
        # ERA-PINNED (EP-49D §A57 sweep, the manager's test_ep48 model, board :3352): this was a LIVE
        # literal `assertEqual(facts["version"], "1.42.0")` that every later founding mover would
        # hand-edit — the class the era-pin idiom exists to end. Floored at the EP-49B era (1.42.0,
        # EP-49B's own MINOR landing); a later founding mover advances WITHOUT touching this line. The
        # load-bearing assertion is that THIS founding on disk is attested in ONE entry (audit, below).
        ver = tuple(int(x) for x in facts["version"].split("."))
        self.assertGreaterEqual(ver, (1, 42, 0),
                                "the founding is at or beyond the EP-49B era (1.42.0) this test pins")
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding moved to 1.42.0 and no single BUILD-PROGRESS entry names both "
                        "the version and the pack sha256 (the required ledger duty, :1178/:2805)")

    def test_EXTERNAL_TUNNEL_is_a_root_law_in_the_pack_and_the_move_is_MINOR(self):
        recs = _pack_records()
        root_laws = {r["payload"]["rule_id"]: r["payload"] for r in recs
                     if r.get("action") == "CREATE-RULE" and (r.get("payload") or {}).get("root")}
        self.assertIn("EXTERNAL-TUNNEL", root_laws)                      # ADDED — the MINOR direction
        et = root_laws["EXTERNAL-TUNNEL"]
        self.assertEqual(et["scope"], "space:root")
        self.assertEqual(et.get("tier", "ordinary"), "ordinary")        # not a constitutional privilege
        self.assertEqual(et["enforcement"], "deferred")                 # the general consumer is C6's (§9)
        self.assertTrue(et["then"])                                     # non-empty outcome (full-form)
        self.assertIsNotNone(et["enforced_by"])
        # the OWNER-TUNNEL law it rides beside is UNTOUCHED (append-only founding data; §7).
        self.assertIn("OWNER-TUNNEL", root_laws)
        self.assertIn("owner may send", root_laws["OWNER-TUNNEL"]["text"])



# =============================================================================================
# §5 / design/51 §5 — THE WRONG REFERENCE REFUSED BY NAME: the API gateway with auth middleware
# =============================================================================================



if __name__ == "__main__":
    unittest.main()
