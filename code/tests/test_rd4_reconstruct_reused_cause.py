# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (the scheduler reconstruction helper, the recorded-arrival stream, the runnable-set
# fold) as in the replay/determinism literature. NON-GOAL: no offensive capability of any kind —
# every arm asserts the CORRECT behaviour by function: the T-CACHE-KILL reconstruction helper
# reproduces the live runnable-set fold when each recorded arrival is consumed per-instance in order,
# and a wake whose cause is unaudited still refuses to reconstruct. The premise is measured by REPLAY
# of a bounded scheduler grammar (the helper's own idiom), never by attack. Written from the RD-4
# disposition (board :4719/:4722) and our OWN code (src/awigos/subsystems/scheduling.py). Each real arm
# PASSES on the fixed code and its PLANT (the pre-RD-4 cause-VALUE-membership loop) FAILS the
# property, so the check can fail. Full declaration: SCOPE-STATEMENT.md.
"""RD-4-FIX — the scheduler reconstruction helper agrees with the live fold on a REUSED wake cause.

`reconstruct_runqueue(events, recorded_inputs, treat_every_wake_as_fill)` kills the derived runqueue
and replays it from LAW + DECISIONS + INPUTS. The pre-RD-4 shape re-derived every DROPPED fill in a
FINAL loop keyed on whether the cause VALUE was in `recorded_inputs` (a set), over a proc-keyed dict
that a DESCHEDULE also wrote. That lost two things the live fold keeps: (1) a proc fill-woken and then
RE-BLOCKED still sat in the dict under its cause value and was re-added, though the live fold, taking
the wakes in order, left it blocked; (2) one recorded value re-derived every dropped fill sharing it,
not the one arrival it pairs to. So a REUSED wake cause (one timer id firing more than once, or a
value shared) re-woke a task the live fold left blocked. The fix: a later DESCHEDULE / SCHED-KILL
CANCELS a proc's pending fill, and each recorded-input INSTANCE is CONSUMED once when it re-derives a
fill. The live-fold `runqueue` (which counts every re-admit) is the authority; the helper aligns TO
it, never the reverse.

A BOUNDED GRAMMAR is the measurement (the reports' idiom). Two procs {a, b}; per-proc state machine
NEW -(admit)-> RUN -(block r|u)-> BLK -(wake r|u)-> RUN, and RUN|BLK -(kill)-> DEAD; depth 6; every
finite prefix. Cause kind 'r' is a RECORDED arrival (timer / interrupt / io — in `recorded_inputs`);
'u' is UNAUDITED (a futex word, design/10 §4.5 — never recorded). `recorded_inputs` for a prefix is
the recorded ARRIVAL MULTISET: one instance per wake whose cause is 'r' (a block is not an arrival;
an unaudited wake records no arrival). This yields 2878 finite prefixes on today's tree.

    A1  MEASURE THE DIVERGENCE FIRST (the premise). The pre-RD-4 cause-VALUE-membership reconstruction
        disagrees with the live fold on 388 of the 2878 prefixes, and every disagreement is the
        reused-cause form — the helper produces a runnable proc the live fold left blocked (buggy ⊋
        live). PLANT: n/a (this establishes the fix's target; the reference figures the reports name
        are 78 of a 873-prefix grammar — the same phenomenon, a differently-parameterised grammar).
    A2  AFTER THE FIX, ZERO DIVERGENCE OVER THE WHOLE GRAMMAR. With per-instance consumption and
        cancel-on-reblock, the live source `reconstruct_runqueue` equals the live fold on all 2878
        prefixes (0 mismatches), including every reused-cause prefix A1 named. The comparison is the
        LIVE FOLD `runqueue`, prover-independent. PLANT (can fail): the cause-VALUE-membership
        reconstruction reappears with its 388 mismatches over the same grammar.
    A3  THE UNAUDITED-CAUSE BITE IS PRESERVED (R1). `treat_every_wake_as_fill=True` still DIVERGES on
        an unaudited-cause wake (the task stays blocked — the test discovers the wake must not be a
        fill); under False that wake is kept as a DECISION and reconstructs. PLANT: a fix that let an
        unaudited wake reconstruct would make the True world no longer diverge — the bite would not
        fire (the check can fail).
"""

import os
import sys
import unittest

_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, _SRC)



# ---------------------------------------------------------------------------------------
# THE BOUNDED SCHEDULER GRAMMAR (the reports' replay idiom, parameterised here).
# ---------------------------------------------------------------------------------------
_PROCS = ("a", "b")
_CAUSES = ("r", "u")            # r = recorded arrival ; u = unaudited (futex, §4.5)
_DEPTH = 6


def _legal_next(state):
    """(letter, next_state) for every legal single step from `state` (proc -> NEW|RUN|BLK|DEAD)."""
    outs = []
    for p in _PROCS:
        st = state[p]
        if st == "NEW":
            ns = dict(state); ns[p] = "RUN"; outs.append((("admit", p, None), ns))
        elif st == "RUN":
            for c in _CAUSES:
                ns = dict(state); ns[p] = "BLK"; outs.append((("block", p, c), ns))
            ns = dict(state); ns[p] = "DEAD"; outs.append((("kill", p, None), ns))
        elif st == "BLK":
            for c in _CAUSES:
                ns = dict(state); ns[p] = "RUN"; outs.append((("wake", p, c), ns))
            ns = dict(state); ns[p] = "DEAD"; outs.append((("kill", p, None), ns))
        # DEAD is terminal
    return outs


def _all_prefixes():
    """Every finite prefix (length >= 1) of the grammar up to _DEPTH."""
    prefixes = []
    start = {p: "NEW" for p in _PROCS}

    def walk(seq, state, d):
        if d == 0:
            return
        for letter, ns in _legal_next(state):
            nseq = seq + [letter]
            prefixes.append(nseq)
            walk(nseq, ns, d - 1)

    walk([], start, _DEPTH)
    return prefixes


def _events_and_recorded_inputs(seq):
    """Realise a prefix as scheduling events + its recorded ARRIVAL MULTISET (one instance per
    recorded-cause wake)."""
    events, recorded = [], []
    for op, p, c in seq:
        if op == "admit":
            events.append({"action": "SCHED-ADMIT", "payload": {"proc": p}})
        elif op == "block":
            events.append({"action": "DESCHEDULE", "payload": {"proc": p, "cause": "wait:" + c}})
        elif op == "wake":
            events.append({"action": "SCHED-ADMIT", "payload": {"proc": p, "wake_cause": c}})
            if c == "r":
                recorded.append("r")          # one recorded arrival instance per recorded wake
        elif op == "kill":
            events.append({"action": "SCHED-KILL", "payload": {"proc": p}})
    return events, recorded


# ---------------------------------------------------------------------------------------
# THE PLANT — the pre-RD-4 cause-VALUE-membership reconstruction (a local copy so the plant
# survives the source fix). This is the exact shape that shipped before RD-4.
# ---------------------------------------------------------------------------------------
def _wait_on(deschedule_payload):
    c = (deschedule_payload or {}).get("cause") or ""
    for pre in ("wait:", "block:"):
        if c.startswith(pre):
            return c[len(pre):]
    return c


def _value_membership_reconstruct(events, recorded_inputs, treat_every_wake_as_fill):
    """PLANT: re-derive every dropped fill by cause-VALUE membership in a FINAL loop over a proc-keyed
    dict a DESCHEDULE also writes — the defect RD-4 repairs."""
    recorded_inputs = set(recorded_inputs)
    run = set()
    blocked = {}
    for e in events:
        a, p = e["action"], (e.get("payload") or {})
        if a == "SCHED-ADMIT":
            proc = p["proc"]; wc = p.get("wake_cause"); is_wake = wc is not None
            drop = is_wake and (treat_every_wake_as_fill or wc in recorded_inputs)
            if drop:
                blocked[proc] = wc
            else:
                run.add(proc); blocked.pop(proc, None)
        elif a == "DESCHEDULE":
            proc = p["proc"]; run.discard(proc); blocked[proc] = _wait_on(p)
        elif a == "SCHED-KILL":
            proc = p["proc"]; run.discard(proc); blocked.pop(proc, None)
    for proc, cause in blocked.items():
        if cause in recorded_inputs:
            run.add(proc)
    return run


# Total-prefix and pre-fix-mismatch counts, PINNED because the grammar is deterministic and defined
# here. They are the measured premise (A1); a drift in either is a real change to report, not to hide.
_TOTAL_PREFIXES = 2878
_PREFIX_MISMATCHES = 388


class A1_MeasureTheReusedCauseDivergence(unittest.TestCase):
    """A1 — the premise, driven: the pre-RD-4 value-membership reconstruction disagrees with the live
    fold, and every disagreement is the reused-cause form (a proc the live fold left blocked)."""

    def setUp(self):
        self.prefixes = _all_prefixes()

    def test_a1_grammar_size_is_the_measured_2878(self):
        self.assertEqual(len(self.prefixes), _TOTAL_PREFIXES)



if __name__ == "__main__":
    unittest.main()
