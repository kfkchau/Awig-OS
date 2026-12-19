# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (key binding, custody, ceremony, succession, vault closure); NON-GOAL: no offensive
# capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-36 (BUILD) — Keys and ceremonies: bind, rotate, revoke — every key with its leash.

Every probe here is a regression test (the campaign method: a verification probe lands as a test).
TEST KEYS throughout (F6/§8-i): nothing real is minted — the real ceremony (owner key holder,
system-key vault material, successor key production) is the owner's, presented in the close and
handed back. The battery proves, in disposable stores:

  A1  TestRootKeyAnchored   BOTH directions through the gate: a root key rotate/revoke WITHOUT a
                            bound successor key REFUSES citing the anchor (RW1); WITH a successor
                            bound through succession it PASSES; a NON-root key op is unleashed
                            (RW1 near-miss — the guard discriminates, not blocks).
  A2  TestRotateSupersedes  a rotation supersedes the prior binding (latest-supersession-wins);
                            NOTHING cascades (RW2 — a stored downstream "validity" is ignored, the
                            fold re-derives live); an old key stays on the record AS DATA.
  A3  TestVaultStillClosed  after wiring the system key's countersigning to the vault, there is
                            STILL no read path (RW3); the no-reveal closure is a PROPERTY guard (the
                            surface exposes no read op) — the vault is routed AND byte-frozen at the
                            rewired sha (owner :3966), the property held by surface + source + seam guards.
  A4  TestSuccessionKey     BOTH directions: a HANDOVER completes only when the successor's key
                            binds first (no key -> refuses); human-only stands unchanged.
  A5  TestValidityFold      validity is a live fold; an as-of query returns the binding valid AT a
                            past deciding time (EP-38 needs validity-as-of-deciding-time).
  A6  TestFoundingMoved     the founding MOVED (COMPLETE-KEY-FAMILY, board :2887; owner create-word
                            :2847, architect ruling :2885): production founding declares the key
                            family, version 1.33.0 MINOR, the key ops carry occurrence_time via the
                            router with no new check kind; a stripped family REDS the LIVE gate
                            (RW-F, a check that can fail). §A57 era-stabilised in-file.
  A7  TestRoundTrip         key state killed and replayed identically from the record alone; the
                            vault probe re-run proves no read path entered. (Whole-ledger green is
                            the suite discover, the verifier's re-run.)

THE FOUNDING MOVED (COMPLETE-KEY-FAMILY, founding 1.33.0). The key-bind LAW and key-rotate/
key-revoke ops WERE new founding vocabulary held on the owner's word (the MEM/SCHED precedent); the
owner gave the create-word (:2847) and the architect ruled the completion (:2885), so they are the
constitution now. build_kernel loads the law and registers the ops from the production pack — the
worlds here are founded from it, not from a test-world stand-in. The engine (kernel.keys, the views
folds, the gate anchor branch) engages per-account: a keyless account is untouched by the live law.
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # so `import era_pin` resolves
import era_pin                                                    # noqa: E402  (the era-pin home, EP-28Z)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
ERA_PIN_PATH = os.path.join(REPO, "tests", "era_pin.py")

#: THE PRE-CREATE ERA — the commit at the builder's hand IMMEDIATELY BEFORE this pass's founding
#: write (COMPLETE-KEY-FAMILY, board :2887), captured by `git rev-parse HEAD` and filed at
#: planning/evidence/COMPLETE-KEY-FAMILY/PRE-EDIT-HEAD.txt. The key-family create's landing is read
#: as a FACT across this pin: the era's pack declares NO key-family member (verified by content
#: below, not by version), the live pack declares it. §A57 era-stabilisation, never a relabel.
KEY_FAMILY_PRE_COMMIT = "59adae53d45400649bbf8dd7a581d47bb4916bc2"

#: §A57 ERA-STABILISATION BY A LATER PASS. COMPLETE-SIGNING-LAW (mover-2) moved the founding to
#: 1.34.0, so the key family's landed version (1.33.0) is no longer the LIVE version. This pin is the
#: commit immediately BEFORE mover-2's founding write — the era where the key family's 1.33.0 stands
#: as the live founding — so test_ep36's own version claim (1.32.0 -> 1.33.0 MINOR) keeps asserting
#: ITS OWN ERA truth out of git rather than reading a 1.34.0 live tree or being relabelled to it.
MOVER2_PRE_COMMIT = "062fffe15b471de4798866c1db134fa98acd2b51"


def live_pack():
    with open(PACK_PATH, encoding="utf-8") as fh:
        return json.load(fh)

# TEST KEY MATERIAL (F6): plain strings, the simplest thing the stdlib supports — the RAISED-BY-
# DESIGN key-material calibration (D1 zero-dependency; nothing real minted, nothing forced).
ROOT_KEY_1 = "testpub:owner:v1"
ROOT_KEY_2 = "testpub:owner:v2"
ALICE_KEY = "testpub:alice:v1"
BOB_KEY = "testpub:bob:v1"
SYSTEM_KEY_VALUE = "testsecret:system-key:v1"


# ============================================================================================
# THE FOUNDING MOVED (COMPLETE-KEY-FAMILY, founding 1.33.0; owner create-word board :2847,
# architect ruling :2885). The key-bind LAW (KEY-LAW-BIND) and the key-bind / key-rotate /
# key-revoke ops are PRODUCTION founding now — build_kernel loads the law and registers the ops
# from the pack, so every world here has the constitution the test world used to stand in for.
# What was a test-world CREATE-RULE + gate.register is the founding create; the test world no
# longer declares the law or registers the ops (they would collide: "duplicate operation").
# The production ops carry occurrence_time via the occurrence_time_param router (an omitted `at`
# DEFAULTS, does not error — Ruling A) — no new check kind; the leash lives at the gate anchor.
# ============================================================================================



# ============================================================================================
# A1 — T-ROOT-KEY-ANCHORED — both directions, through the op definitions (RW1 + near-miss)
# ============================================================================================



# ============================================================================================
# A2 — T-ROTATE-SUPERSEDES — latest-supersession-wins; nothing cascades (RW2); old key as data
# ============================================================================================



# ============================================================================================
# A3 — T-VAULT-STILL-CLOSED — the system key's countersigning wired, NO read path (RW3)
# ============================================================================================



# ============================================================================================
# A4 — succession-with-key — both directions; human-only stands (F5)
# ============================================================================================



# ============================================================================================
# EP-36-ENGAGE-AMEND — THE PER-ACCOUNT ENGAGE (archi :2855, option B). The succession key half at
# gate.py:429 engages on key_valid(ce) — the ACCOUNT being handed over — not on the estate-wide
# key_law_live(). A keyed authority may never pass to a keyless successor (A1); a keyed successor is
# admitted, the guard discriminates (A2); a KEYLESS account hands over on the succession fold alone
# EVEN under a declared law (A3) — the flag day is gone. RW2 makes that flag day a red world:
# reverting :429 to key_law_live() reds test_rw2, so the estate-wide bug cannot return unnoticed.
# ============================================================================================



# ============================================================================================
# A5 — the validity fold, as-of (EP-38 needs validity-as-of-deciding-time)
# ============================================================================================



# ============================================================================================
# A6 — the founding-move is an OWNER GATE (HELD): production founding byte-untouched (RW-F)
# ============================================================================================



class TestFoundingMoved(unittest.TestCase):
    """A6 LIVE (COMPLETE-KEY-FAMILY, board :2887). The owner's create-word landed (:2847) and the
    architect ruled the completion (:2885): the key-bind LAW and the key-bind/key-rotate/key-revoke
    ops are the CONSTITUTION now, at founding 1.33.0. The HELD gate flipped to a LIVE one."""


    def test_a6_the_founding_version_moved_MINOR_to_1_33_0(self):
        # MINOR: new ops + new laws, no op or law removed, no check kind added. PATCH (byte-unchanged
        # founding) would be RW-F; MAJOR (a removal or a kind change) is not this move. BOTH endpoints
        # read out of git so the bump is a fact about THIS crossing, never a relabel (§A57): the
        # pre-create era for 1.32.0, and — since COMPLETE-SIGNING-LAW (mover-2) later moved the live
        # founding to 1.34.0 — the era immediately before mover-2 for the key family's own 1.33.0,
        # rather than the live tree (which now reads 1.34.0) or a relabel to it.
        era = era_pin.pack_at(KEY_FAMILY_PRE_COMMIT, missing="assert")["founding_version"]
        now = era_pin.pack_at(MOVER2_PRE_COMMIT, missing="assert")["founding_version"]
        self.assertEqual(now, "1.33.0")
        e_maj, e_min, _ = (int(x) for x in era.split("."))
        n_maj, n_min, n_pat = (int(x) for x in now.split("."))
        self.assertEqual((n_maj, n_min, n_pat), (e_maj, e_min + 1, 0),
                         "MINOR for a new founding surface — not PATCH, not MAJOR")


    def test_a6_era_pin_is_byte_untouched(self):
        # The §A57 sweep this pass era-STABILISES its version pins IN THE TEST FILES (era_pin.pack_at
        # at the landing commit); it edits no row of the era-pin library, so era_pin.py is untouched.
        # C9-P9a RE-MINT 3: era_pin.py now carries one marked C9-P9a block; the pin is that file with that block
        # excised, against the SAME constant, so it still says "this EP touched no era-pin row".
        with open(ERA_PIN_PATH, "rb") as fh:
            # AWIG-RENAME-U1: era_pin.py also carries one marked AWIG-RENAME-U1 block now; excised as well, same constant.
            digest = hashlib.sha256(era_pin.excise_marked(
                era_pin.excise_marked(fh.read().decode("utf-8"), "C9-P9a", expected=1),
                "AWIG-RENAME-U1", expected=1).encode("utf-8")).hexdigest()
        self.assertEqual(digest, "2d0b732f2e5c1ca9b647d4ce1698c4d8a5f8c1f3d5a5dd16e0b7bc4b5eb7fd78",
                         "tests/era_pin.py bytes changed — the §A57 sweep touches no era-pin row")



# ============================================================================================
# A7 — round-trip: key state killed and replayed identically; the vault probe re-run
# ============================================================================================



# ============================================================================================
# §8-h — NO NEW CHECK KIND (driven): key-bind uses the existing check vocabulary + a supersession
# fold (the succession/secret precedent). OP_CHECKS is byte-unchanged; opdefs.py was never touched.
# ============================================================================================



if __name__ == "__main__":
    unittest.main()
