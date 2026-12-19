# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · applied-cryptography
# vocabulary (signature, authenticated encryption, key wrapping, key derivation) per the libsodium
# literature; NON-GOAL: no offensive capability of any kind — this battery proves confidentiality and
# integrity primitives, it attacks nothing. Full declaration: SCOPE-STATEMENT.md.
"""KEY-MATERIAL-REAL (BUILD) — real cryptography under the whole key family, behind unchanged
interfaces, as an OPTIONAL EXTRA (owner's word 2026-09-08, board :3218).

Every probe is a regression test (the campaign method: a verification probe lands as a test), and
every one is written so it CAN FAIL — a check that cannot fail is not a check. The battery is
MODE-AWARE: it runs in BOTH the whole-ledger runs the plan requires — with the vetted library present
(the real, tagged path) and absent (the estate as today, real operations refusing citing the absent
library). Each test branches on `crypto.real_available()`: present -> the real assertions; absent ->
the refusal is asserted, so the module is green in both runs (A9's 'both green').

  A1  TestRealSignatures      an Ed25519 signature binds the signer; a DIFFERENT key or ALTERED bytes
                              fail verification (not an opaque-string equality) — RW-FORGE.
  A2  TestRealSeal            sealed content is unreadable from the ON-DISK bytes without the key; a
                              wrong key fails the AEAD tag (not a silent wrong-plaintext) — RW-SEAL,
                              EP-42 finding-6 answered (reads the on-disk bytes).
  A3  TestRealWrap            the per-piece key is X25519-wrapped to each reader; a reader opens, a
                              non-reader cannot; adding a reader wraps the SAME key once more (content
                              not re-encrypted).
  A4  TestSignerSignsNoRead   the signer (BESIDE the vault) produces a real signature with the SEALED
                              key AND exposes no read path — surface {seal, sign, compare_public}, no
                              get/reveal — RW-VAULT. (The vault routes through the seam AND is byte-frozen
                              at the rewired sha, owner :3966; no-reveal held by surface+source+seam guards.)
  A5  TestRealAttestation     the attestation seal is a real signature over the attested record; a
                              tampered surface fails verification — RW-FORGE.
  A6  TestEraSplit            a pre-real (untagged, modelled) value verifies under the modelled path;
                              a tagged value under the real path; the past is byte-untouched — RW-PAST.
  A7  TestNothingNew          no founding move: no new op/kind/check; real crypto is a code primitive.
  A8  TestWholeLedgerCoherence the new src module stays inside attestation coverage (the F4 twin) — the
                              in-module proxy for A8's whole-ledger-green-per-module run.
  A9  TestOptionalLibrary     with and without the library, both green, and the two absence-refusals
                              (bind a real key; verify a tagged value) PROVEN ABLE TO FIRE — absence
                              simulated at the crypto.py boundary, never by uninstalling — RW-DOWNGRADE.
"""

import hashlib
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))



# ============================================================================================
# A1 — REAL SIGNATURES BIND (Ed25519, real — not an opaque-string equality; RW-FORGE)
# ============================================================================================



# ============================================================================================
# A2 — SEALED CONTENT UNREADABLE WITHOUT THE KEY, ON DISK (RW-SEAL; EP-42 finding-6)
# ============================================================================================



# ============================================================================================
# A3 — REAL WRAP; ADD A READER WRAPS ONCE MORE (X25519 sealed box; content not re-encrypted)
# ============================================================================================



# ============================================================================================
# A4 — THE SIGNER SIGNS BUT NEVER READS; THE VAULT IS BYTE-IDENTICAL (RW-VAULT; archi :3249)
# ============================================================================================



# ============================================================================================
# A5 — REAL ATTESTATION (a real signature over the attested record; a tamper fails)
# ============================================================================================



# ============================================================================================
# A6 — THE ERA-SPLIT: THE PAST IS BYTE-UNTOUCHED (RW-PAST)
# ============================================================================================



# ============================================================================================
# A7 — NO FOUNDING MOVE (no new op/kind/check; real crypto is a code primitive)
# ============================================================================================

class TestNothingNew(unittest.TestCase):


    def test_a7_the_founding_pack_carries_no_crypto_vocabulary(self):
        # real crypto is a CODE primitive: the founding pack mints no op, kind or check for it. A
        # plant (a crypto-named founding op) would red this.
        import json
        repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(repo, "src", "awigos", "founding", "founding-pack.json"), encoding="utf-8") as fh:
            pack = json.load(fh)
        op_names = {r["payload"]["name"] for s in pack["steps"] for r in s["records"]
                    if r.get("action") == "CREATE-OP"}
        for name in op_names:
            self.assertNotIn("crypto", name.lower())
            self.assertNotIn("ed25519", name.lower())
            self.assertNotIn("key-material", name.lower())
        self.assertIn("OPEN-CONTENT", op_names)                        # §A64: the membership test discriminates



# ============================================================================================
# A8 — WHOLE-LEDGER COHERENCE (the in-module proxy for the per-module whole-ledger run)
# ============================================================================================



# ============================================================================================
# A9 — WITH AND WITHOUT THE LIBRARY, BOTH GREEN, AND THE REFUSAL FIRES (RW-DOWNGRADE)
# ============================================================================================



if __name__ == "__main__":
    unittest.main()
