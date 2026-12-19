"""EP-32 (BUILD) — M7: GOVERN THE SCHEDULER AT THE METAL. The battery + the red worlds.

design/10 §4 is the scheduling row catalogue, entire: policy = LAW; admit/block/wake/reap/halt/kill
= DECISION; ticks + wake-causing arrivals = INPUT; runnable-set / clock reads = CACHE; sched_yield +
per-tick dispatch = STREAM. THE CLOCK IS A SENSOR — replay never consults the wall clock.

THE ONE SENTENCE: the scheduler is the LAST assume and the STRICTEST, because a real-time promise is
a TEMPORAL identity, not only a semantic one — governance must hold the deadline without recording
per-dispatch, proven by RATE, not by luck.

SPLIT (host vs guest/MAX). Everything here runs on the HOST at the record/model level. Three items
are the guest / gov-builder-max dispatch and are NOT done here: A4's T-REALTIME-BOUND MEASUREMENT
(value + margin on the validation kernel), A5's records-per-dispatch MEASUREMENT at real rate under a
kernel dispatch storm, and A7's full kernel-replaced conformance run on BOTH kernels. This file
builds the FRAMES (rt_dispatch, records_per_dispatch, the classification, the carve-out) and drives
their STRUCTURAL shape and their teeth (R1-R5); it does NOT boot the guest and produces no on-metal
figure. The real-time ASSUME does not flip on this seat's word — the owner reads the measured margin.

NO LAW IS CREATED. All five SCHED-LAW (ADMIT/ORDER/PRIORITY/HALT/KILL-CHAIN) are LIVE DANGLES and
HELD OWNER-GATES — a create needs the owner's word (stop condition 3). THE WRONG-REFERENCE TRAP: the
five are cited on the founding pack's `law_cited` surface, NOT on cite/rule_cited — read the wrong
surface and they look like forecast (the two-surface slip C6's builder caught for comms).

MODE: every verdict here is DRIVEN (a command over the tree), never READ.
"""

import copy
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "src"))
sys.path.insert(0, _HERE)                                    # so `import era_pin` resolves (EP-28Z)

from era_pin import pack_at  # noqa: E402


def created_rules(recs):
    """The rule_ids the pack CREATES (a CREATE-RULE record declares one)."""
    return {r["payload"]["rule_id"] for r in recs if r.get("action") == "CREATE-RULE"}


def law_cited_surface(recs):
    """The set of law names cited on the `law_cited` surface of op DEFINITIONS — the surface the
    authoring drive MISSED (it read only cite/rule_cited). THE NAMED WRONG-REFERENCE TRAP: the five
    SCHED-LAW live here, not on cite/rule_cited, so reading the wrong surface reports them forecast."""
    cited = set()
    for r in recs:
        d = (r.get("payload") or {}).get("definition") or {}
        if d.get("law_cited"):
            cited.add(d["law_cited"])
    return cited


def sched_ops_and_the_law_each_cites(recs):
    """{op name -> law_cited} for every shipped op citing a SCHED-LAW — the countersign's driven
    fact that SIX ops cite the five laws (live dangles), read off the law_cited surface."""
    out = {}
    for r in recs:
        pl = r.get("payload") or {}
        d = (pl.get("definition") or {})
        if r.get("action") == "CREATE-OP" and str(d.get("law_cited", "")).startswith("SCHED-LAW"):
            out[pl["name"]] = d["law_cited"]
    return out



# ---------------------------------------------------------------------------------------
# A8 — DRIVEN. The §A57 era-pin sweep — no law created, so no sweep; the mechanism is R5.
# ---------------------------------------------------------------------------------------
#: EP-32's era — the commit at which this suite first landed. EP-32 minted NO SCHED-LAW (all five held
#: owner-gates), so the founding did not move and stayed at EP-31's landing 1.31.0. A8's two version
#: assertions are stored copies of that computable value (the estate's named class, test_ep26:1234) and
#: read THIS era rather than the live tree, so a later lawful bump (EP-35's 1.31.0 -> 1.32.0 era boundary)
#: no longer reds a claim that was only ever about EP-32's own window.
EP32_ERA_COMMIT = "cb1bde1f50d3010b00e931d550d3722048b1b1e5"


class A8_A57EraPinSweep(unittest.TestCase):
    """§A57: any SCHED-LAW this build creates would red downstream version/dangle pins, swept to
    pack_at(era). THIS build creates NO SCHED-LAW (all five held), so NO sweep is performed and the
    founding_version does NOT move. A8 asserts the no-op is HONEST; R5 exhibits the sweep MECHANISM
    on a copy."""


    def test_a8_the_era_pin_tool_is_the_sweep_instrument(self):
        # the sweep reads a NAMED COMMIT's pack, never the live tree — pack_at is that instrument.
        # [DOCUMENTED FLIP — MAINT-EP31-32-VERSION-REPIN, 2026-09-03, §A57. Was `pack_at("HEAD")` — the
        # LIVE tree, which this row's own comment says the instrument must NOT read; EP-35's 1.31.0 ->
        # 1.32.0 bump reddened it. Now reads a genuinely NAMED commit (EP32_ERA_COMMIT, EP-32's era at
        # 1.31.0), which is what "reads a NAMED COMMIT's pack, never the live tree" always meant.]
        self.assertEqual(pack_at(EP32_ERA_COMMIT)["founding_version"], "1.31.0")



if __name__ == "__main__":
    unittest.main()
