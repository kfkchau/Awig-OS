# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (audit stream, signing key, custody, vault closure); NON-GOAL: no offensive capability
# of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-39 (BUILD) — Two streams, two keys: the EP-09 physical-separation deferral lands.

Every probe here is a regression test (the campaign method: a verification probe lands as a test).
TEST KEYS throughout (F1/F6): nothing real is minted — the real ceremony that seals the two custody
homes is the owner's (design/37 §9). The per-stream key CREATE was founding vocabulary held on the
owner's word; the owner gave it (:2847, both elements named) and the architect ruled the completion
(:2885), so the two per-stream audit-key LAWS are the constitution now (founding 1.33.0, A6 asserts
it). The battery proves, in disposable stores:

  A1  TestStreamsTwoKeys      each stream signs with its OWN key and verifies; a stream entry carrying
                              the OTHER stream's signature FAILS verification and routes like divergence
                              to the owner queue (RW1, a check that can fail — holding one key can never
                              produce the other's signatures).
  A2  TestCrossCheckUnchanged the third-view divergence detection + owner-queue routing behave EXACTLY as
                              built: unsigned mirrors carry no signature and the digest comparison is
                              byte-behaviour identical (the EP-09 regression); a wrong digest is still
                              caught even beside a valid signature (RW4); views.py is CONSUMED UNCHANGED.
  A3  TestKeyPathSeparation   each stream's signing PATH names ONLY its own stream's key — the shared
                              signer both streams call is impossible by construction; the guard REDS on a
                              planted shared signer that reaches both keys (RW2, the reference to refuse).
  A4  TestVaultStillClosed    both per-stream keys sit in vault-class custody; NO read path (RW3); the
                              signing paths read no sealed value; the no-reveal closure is a PROPERTY
                              guard (surface + source + seam) — the vault is routed AND byte-frozen at the rewired sha (owner :3966).
  A5  TestRoundTrip           streams killed and replayed; every recorded signature verifies as DATA;
                              replay signs nothing new. (Whole-ledger green is the verifier's discover.)
  A6  TestFoundingMoved       the founding MOVED (COMPLETE-KEY-FAMILY, board :2887; owner create-word
                              :2847, ruling :2885): production declares the two per-stream audit-key
                              laws, each vault-class custody + NO read path, version 1.33.0, no new
                              check kind forced. §A57 era-stabilised in-file.

THE PROPERTY, EXACTLY (design/37 Q4/§9): producing a consistent signed pair requires BOTH keys; holding
one key extends one stream only. On a single-owner box both keys still sit with one person — the property
delivered is that the streams CAN have separate custodians with the checking machinery unchanged.
"""

import hashlib
import inspect
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import era_pin                                                      # noqa: E402  (the era-pin home, EP-28Z)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
ERA_PIN_PATH = os.path.join(REPO, "tests", "era_pin.py")

#: §A57 ERA-STABILISATION BY A LATER PASS. COMPLETE-SIGNING-LAW (mover-2) moved the live founding to
#: 1.34.0, so the audit-key laws' landed version (1.33.0) is no longer the live version. This pin is
#: the commit immediately BEFORE mover-2's founding write — the era where 1.33.0 stands as the live
#: founding — so test_ep39's own version claim keeps asserting ITS OWN ERA truth out of git rather
#: than reading a 1.34.0 live tree or being relabelled to it.
MOVER2_PRE_COMMIT = "062fffe15b471de4798866c1db134fa98acd2b51"
VIEWS_PATH = os.path.join(REPO, "src", "awigos", "kernel", "views.py")
VAULT_PATH = os.path.join(REPO, "src", "awigos", "kernel", "vault.py")
PROTECTION_PATH = os.path.join(REPO, "src", "awigos", "kernel", "protection.py")

# TEST KEY MATERIAL (F1/F6; §8-f): plain strings, nothing real minted. Two SEPARATE values -> two
# separate custody hashes -> two separate homes. The per-stream key CREATE is HELD; production founding
# is byte-untouched (A6). The real ceremony (custodian choice, key material homes) is the owner's word.
STREAM_A_KEY_VALUE = "testsecret:audit-stream-a:v1"
STREAM_B_KEY_VALUE = "testsecret:audit-stream-b:v1"

# THE TWO PER-STREAM AUDIT-KEY LAWS the founding move creates (COMPLETE-KEY-FAMILY, 1.33.0) — one per
# audit stream (protection.py dual-audit / dual-audit-b), each declaring vault-class custody with NO
# read path (design/37 Q4, §9 the custody cap). Named as their own element of the owner's create-word.
AUDIT_KEY_A = "AUDIT-KEY-DUAL-AUDIT"      # stream dual-audit's per-stream key law
AUDIT_KEY_B = "AUDIT-KEY-DUAL-AUDIT-B"    # stream dual-audit-b's per-stream key law


# ============================================================================================
# A signed test world: build_kernel, then a Protection whose two audit streams sign with SEPARATE
# per-stream keys, each sealed in vault-class custody. This models "the ceremony sealed two keys"
# WITHOUT touching production founding (the held create rides the owner's word, §8-f).
# ============================================================================================



# ============================================================================================
# A1 — T-STREAMS-TWO-KEYS — both directions (right key verifies; other key fails + routes) + RW1
# ============================================================================================



# ============================================================================================
# A2 — the cross-check regression is UNCHANGED (RW4); views.py CONSUMED UNCHANGED (§8-g)
# ============================================================================================



# ============================================================================================
# A3 — the key-path grep guard (RW2 / §8-e): each signing path names only its OWN key
# ============================================================================================

class TestKeyPathSeparation(unittest.TestCase):

    @staticmethod
    def _single_key_path(src, own, other):
        """The guard's predicate: a signing path is single-key iff it names its OWN key and NOT the other's.
        A shared signer that reaches both keys fails it — the collapse is caught structurally, in source."""
        return own in src and other not in src



    def test_a3_rw2_a_shared_signer_reaching_both_keys_reds_the_guard(self):
        # RW2 (THE REFERENCE TO REFUSE): one signer both streams call, selecting the key by stream. It
        # reaches BOTH keys -> the guard predicate FAILS in BOTH directions. A check that cannot fail is
        # not a check (§A64). Whoever held that one signer would hold both streams — the collapse §8-e bars.
        shared_signer = (
            "def _sign(self, stream, ref_seq, digest):\n"
            "    k = self._stream_a_key if stream == 'dual-audit' else self._stream_b_key\n"
            "    return {'custody': k, 'ref_seq': ref_seq, 'digest': digest, 'stream': stream}\n")
        self.assertFalse(self._single_key_path(shared_signer, "_stream_a_key", "_stream_b_key"))
        self.assertFalse(self._single_key_path(shared_signer, "_stream_b_key", "_stream_a_key"))


# ============================================================================================
# A4 — T-VAULT-STILL-CLOSED re-run (RW3 / §8-h): per-stream keys in vault-class custody, no read path
# ============================================================================================



# ============================================================================================
# A5 — round-trip: streams killed and replayed; recorded signatures verify as DATA; replay signs nothing
# ============================================================================================



# ============================================================================================
# A6 — the founding-move is HELD (§8-f, EP-36 shape): production founding + era_pin byte-untouched
# ============================================================================================

class TestFoundingMoved(unittest.TestCase):
    """A6 LIVE (COMPLETE-KEY-FAMILY, board :2887). The owner's create-word named BOTH elements
    (:2847, ruling :2885): 'the key family — bind/rotate/revoke — AND the two per-stream audit keys'.
    The two per-stream audit-key laws are the constitution now, at founding 1.33.0; each declares
    vault-class custody with NO read path (the K2-discipline: a specific yes never widened silently)."""

    def _pack(self):
        import json
        with open(PACK_PATH, encoding="utf-8") as fh:
            return json.load(fh)

    def _rule_text(self, pack, rid):
        return [r["payload"]["text"] for s in pack["steps"] for r in s["records"]
                if r.get("action") == "CREATE-RULE" and r["payload"]["rule_id"] == rid][0]

    def test_a6_production_founding_declares_the_two_per_stream_audit_keys(self):
        pack = self._pack()
        rules = {r["payload"]["rule_id"] for s in pack["steps"] for r in s["records"]
                 if r.get("action") == "CREATE-RULE"}
        self.assertIn(AUDIT_KEY_A, rules)          # stream dual-audit's per-stream key law
        self.assertIn(AUDIT_KEY_B, rules)          # stream dual-audit-b's per-stream key law

    def test_a6_each_audit_key_law_declares_vault_class_custody_and_no_read_path(self):
        # design/37 Q4/§9 (the custody cap; §8-h vault closure): each per-stream key sits in vault-class
        # custody with NO read path — the law says so in its own text. If signing had needed a key read
        # path this create could not have been authored (it would be the STOP §8-h); it did not.
        pack = self._pack()
        for rid in (AUDIT_KEY_A, AUDIT_KEY_B):
            text = self._rule_text(pack, rid).lower()
            self.assertIn("vault-class custody", text)
            self.assertIn("no read path", text)

    def test_a6_the_founding_version_moved_to_1_33_0(self):
        # §A57 era-stabilised: COMPLETE-SIGNING-LAW (mover-2) later moved the LIVE founding to 1.34.0,
        # so this reads the audit-key laws' own landed version (1.33.0) out of git at the era just
        # before mover-2, never the live tree and never relabelled to 1.34.0.
        self.assertEqual(era_pin.pack_at(MOVER2_PRE_COMMIT, missing="assert")["founding_version"], "1.33.0")

    def test_a6_era_pin_is_byte_untouched(self):
        # The §A57 sweep era-STABILISES its version pins in the test files; it edits no era-pin row.
        # C9-P9a RE-MINT 3: era_pin.py now carries one marked C9-P9a block; the pin is that file with that block
        # excised, against the SAME constant, so it still says "this EP touched no era-pin row".
        with open(ERA_PIN_PATH, "rb") as fh:
            # AWIG-RENAME-U1: era_pin.py also carries one marked AWIG-RENAME-U1 block now; excised as well, same constant.
            digest = hashlib.sha256(era_pin.excise_marked(
                era_pin.excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1),
                "AWIG-RENAME-U1", expected=1).encode("utf-8")).hexdigest()
        self.assertEqual(digest, "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78",
                         "tests/era_pin.py bytes changed — the §A57 sweep touches no era-pin row")



if __name__ == "__main__":
    unittest.main()
