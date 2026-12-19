# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (write-ahead intent, durable watermark, gate, decide region, deferred effect, chain,
# reconciliation sweep). NON-GOAL: no offensive capability of any kind — every test asserts CORRECT
# behaviour by function: an intent row minted and made durable before a deferred effect fires, a
# crash-shaped reopen read as UNKNOWN, an outcome naming the intent it resolves, the census and the
# founding pack untouched. Validate by building/reading, never by attack. Full declaration:
# SCOPE-STATEMENT.md.
"""C8-P15-EFFECT-INTENT-BEFORE-EFFECT (planning/exec/C8-P15-EFFECT-INTENT-BEFORE-EFFECT.md; design/56
B13; §7 P15). DECIDE -> EFFECT -> APPEND gained a durable INTENT step: DECIDE -> INTENT (DURABLE) ->
EFFECT -> OUTCOME. For every act carrying a deferred irreversible effect, `Gate._record_effect_intent`
appends ONE intent row (`EFFECT_INTENT = "op-effect-intent"`, gate.py) under the act's own rule and
waits until IT is durable (`store._await_intent_durable`, a TARGETED primitive — the ordinary
`_await_durable` no-ops inside the decide region, EP-28G W1, untouched) before the effect runs. The
act's own row (success) or the `op-effect-failed` row (raise) then names the intent it resolves
(`intent_ref`, in payload, the `held_ref` idiom). `views.unresolved_intents` derives every intent with
no outcome, read as UNKNOWN — never done, never absent.

CARRY (mtr :5597, standing since the freeze): every gate-written row carries `provenance:
{decided_under, decided_op}` (B16). The new intent row carries them (copied from the act's own
row-to-be, already computed at that point in `execute`); the pre-existing `op-effect-failed` row
(which carried neither) joins the same family through this unit's fence.

  A1  INTENT BEFORE EFFECT, DURABLE. A HANDOVER-shaped synthetic act: the intent row is on the record
      and its targeted durability wait has run (observed via a host-seam sync spy) at the instant the
      effect fires. PLANT (L19): the durability wait removed -> the observer sees zero syncs -> reds.
  A2  A CRASH BETWEEN EFFECT AND APPEND READS UNKNOWN. An intent row written directly through the
      store's ordinary append funnel (never through the gate — the estate's ordinary interrupted-store
      reopen, ordinary means, never a crafted fault into the gate, STOP d), with no outcome row: a
      fresh reopen over the same file reads it as UNKNOWN via `unresolved_intents`, and no fold that
      reads the named op's own action sees a completed act.
  A3  THE TWO OUTCOMES. Success resolves the intent (payload.intent_ref); a raised effect resolves it
      via `op-effect-failed` instead. PLANT: an outcome recorded without naming its intent never
      resolves it (resolution requires the explicit reference, never inferred from the op alone).
  A4  NON-EFFECTING ACTS UNCHANGED. An ordinary act (no deferred effect) writes no intent row; the
      effect-order census still reads the SAME 111 handlers and 0 inline-irreversible.
  A5  REPLAY AND THE CHAIN. The intent row carries `prev_hash` once the era is chain-anchored; two
      independent reopens over an interrupted record reproduce `unresolved_intents` identically; the
      reconciliation sweep's own bookkeeping test (`reconcile._is_bookkeeping`) reads it as bookkeeping
      (never a candidate act).
  A6  NO FOUNDING MOVE, LEDGER GREEN. The founding pack is byte-identical to the BASE this unit was
      dispatched against (sha256 + `founding_version`).

Host only: the hosted (Python) estate, no body, no guest, no boot. Evidence:
planning/evidence/C8-P15-EFFECT-INTENT-BEFORE-EFFECT/.
"""

import hashlib
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

from awigos.bridge import host_seam                                            # noqa: E402


BASE_FOUNDING_VERSION = "1.85.0"  # C9-P5a re-pin (was 1.82.0)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)
BASE_FOUNDING_SHA256 = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"  # C9-P5a re-pin (was 8aef581b)  # C9-P5b re-pin (was e475616c)  # C9-P9f re-pin (was ddab5fe7)



class _SyncSpy:
    """Wraps the live host performer, counting `fdatasync` calls. The seam's own swap mechanism
    (`bridge.host_seam.using`) — never a mock of gate/store internals — so every OTHER host call
    (open_append, fstat, ...) still runs for real; only the syscall this unit's durability wait
    performs is observed."""

    def __init__(self, inner):
        self._inner = inner
        self.fdatasync_calls = 0

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def fdatasync(self, fd):
        self.fdatasync_calls += 1
        return self._inner.fdatasync(fd)


# =================================================================================================
# A1 — INTENT BEFORE EFFECT, DURABLE
# =================================================================================================



# =================================================================================================
# A2 — A CRASH BETWEEN EFFECT AND APPEND READS UNKNOWN
# =================================================================================================



# =================================================================================================
# A3 — THE TWO OUTCOMES
# =================================================================================================



# =================================================================================================
# A4 — NON-EFFECTING ACTS UNCHANGED
# =================================================================================================



# =================================================================================================
# A5 — REPLAY AND THE CHAIN
# =================================================================================================



# =================================================================================================
# A5 (REOPEN :5649/:5650/:5655) — A BACKDATED LAW LEAVES THE INTENT OUT OF RE-ASK
# =================================================================================================



# =================================================================================================
# A6 — NO FOUNDING MOVE, LEDGER GREEN
# =================================================================================================

class TestA6NoFoundingMove(unittest.TestCase):

    def test_a6_founding_pack_byte_identical_to_base(self):
        pack_path = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
        with open(pack_path, "rb") as f:
            raw = f.read()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), BASE_FOUNDING_SHA256,
                         "the founding pack moved a byte — this unit carries NO founding move (A6)")
        pack = json.loads(raw)
        self.assertEqual(pack.get("founding_version"), BASE_FOUNDING_VERSION)



# =================================================================================================
# CARRY (mtr :5597) — op-effect-failed JOINS THE DECIDED_UNDER/DECIDED_OP FAMILY
# =================================================================================================



if __name__ == "__main__":
    unittest.main()
