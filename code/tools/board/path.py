#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture
# vocabulary (a VIEW over planning/build/BOARD-EVENTS.log: the units between now and the comparison
# test, each with its latest board word, read from the events file; writes nothing).
# NON-GOAL: no offensive capability. Validated by running it on the board. Full declaration: SCOPE-STATEMENT.md.
"""path.py - the owner's path report (the architect's hand, 6 Nov 2026, on the owner's word
"how far away?? ... no visibility and expectation management").

    python3 tools/board/path.py            the table of the path to the comparison test
    python3 tools/board/path.py --beside   also the units that run beside the path

THIS TOOL IS A VIEW. It reads planning/build/BOARD-EVENTS.log and writes nothing. Every figure it
prints is read from the board in the run that prints it; nothing is typed in but the plan list's
order and each unit's plain-words name (from planning/method/AWIG-CONSTITUTIONAL-CHANGE-THE-PLAN-LIST-v2-2026-11-02.md).

STATES, from a unit's own board lines, latest first:
    not written      no AUTHORED line yet (a RULED case set does not count)
    written          AUTHORED, not dispatched
    being built      DISPATCHED or RESUMED after the last AUTHORED
    stopped          STOPPED after the last DISPATCHED
    built, 1 hand    CLOSED by mgr after the last DISPATCHED
    built, 2 hands   ... and NOTED by mtr after that close
    done             ... and CLOSED by archi after that (the outer half)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOARD = ROOT / "planning/build/BOARD-EVENTS.log"

# The path to the comparison test, in the plan list's order (its §4 lines 3 and 4; RR1M/RR1N/RR1B
# are the round's end, which DF1 needs). Two chains join at CC12.
# The plan list v3 (6 Nov, the owner's "accept and go"): the main line is FIVE BUILDS in series,
# with the units each build waits for listed before it. TC1 is folded into CC1B (build a), CC3A into
# DF1 (build b2); CC11A with CC11B is build (c1); CC12 is build (c2).
# The owner's ruling of 6 Nov 23:55 (plan list v3 Addendum 4): the target is a FUNCTIONAL constitution
# in the master record's format; the comparison test and the old-vocabulary coverage leave the critical
# path (optional evidence after). (a), (c1) and GL1 start now, side by side.
PATH = [
    ("TE1E", "the clause table rebuilt on the current formula table (its open lines ruled)"),
    ("CC1B", "build (a): the 78 things and the operations born as rows in a copy of the record; starts now on scratch"),
    ("CC2J", "waits-for (b2): the words module refuses a cycle by name"),
    ("DF1", "build (b2): the definition rows and the row checker over the record, every refusal named; after (a)"),
    ("CC11A", "build (c1): the constitution's rules and the law's rules written as allowed regions (CC11B's id retired into it); starts now"),
    ("GL1", "THE FUNCTIONAL DAY: the gate as one loop deciding acts by the region rows, in its own tool folder over the scratch copy; after (c1)'s cut"),
]
BESIDE = [
    ("RR1O", "one committed baseline file for the rebuild tool's figures"),
    ("RR1N", "a read-only count of the rebuild tool's own checks"),
    ("RR1B", "the count of facts in the rebuilt record at zero"),
    ("RR1F", "the count of facts, re-run"),
    ("CC2K", "the five foundation tools re-tied to the current paper and formula table"),
    ("RN1I", "the formula table as a test set: the runner prints only the variants"),
    ("CC2I", "the words module: a tuple as slots (with the sequence and slot words)"),
    ("CC12", "OPTIONAL EVIDENCE, on the owner's word only: the comparison against the old gate's decisions"),
    ("CC8", "views and visibility (after the functional day)"),
]

LINE = re.compile(r"^EVT \| (\d{4}-\d{2}-\d{2}) \| AWIG-([A-Z0-9]+) \| ([A-Z-]+) \| (\w+)")


def events(unit):
    out = []
    with BOARD.open(encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            m = LINE.match(line)
            if m and m.group(2) == unit:
                out.append((n, m.group(1), m.group(3), m.group(4), line))
    return out


def state(ev):
    """The unit's state from its own lines (see the module docstring). An AUTHORED line that
    says NO LAUNCH and names a CASE SET is the unit's cases, not its plan (CC12 :9072)."""
    auth = [i for i, (_, _, v, _, t) in enumerate(ev)
            if v == "AUTHORED" and not ("NO LAUNCH" in t and "CASE SET" in t)]
    disp_all = [i for i, (_, _, v, _, _) in enumerate(ev) if v in ("DISPATCHED", "RESUMED")]
    if not auth and not disp_all:
        return "not written", (ev[-1][1] if ev else "")
    anchor = auth[-1] if auth else -1
    after = ev[anchor + 1:]
    disp = [i for i, (_, _, v, _, _) in enumerate(after) if v in ("DISPATCHED", "RESUMED")]
    if not disp:
        return "written", ev[anchor][1]
    tail = after[disp[-1]:]
    date = tail[-1][1]
    verbs = [(v, s) for _, _, v, s, _ in tail]
    if ("CLOSED", "mgr") in verbs:
        i = verbs.index(("CLOSED", "mgr"))
        rest = verbs[i + 1:]
        if ("CLOSED", "archi") in rest:
            return "done", date
        if ("NOTED", "mtr") in rest:
            return "built, 2 hands", date
        return "built, 1 hand", date
    if ("STOPPED", "mgr") in verbs:
        return "stopped, re-cut pending", date
    return "being built", date


def table(rows, title):
    print(f"\n{title}")
    print("| unit | what it is | state | last board line |")
    print("|---|---|---|---|")
    done = 0
    for uid, what in rows:
        ev = events(uid)
        st, date = state(ev)
        done += st == "done"
        last = f":{ev[-1][0]} ({ev[-1][1]})" if ev else "none"
        print(f"| **{uid}** | {what} | {st} | {last} |")
    print(f"\n{done} of {len(rows)} done at all hands.")


def main(argv):
    n = sum(1 for _ in BOARD.open(encoding="utf-8", errors="replace"))
    print(f"Read off the record: {BOARD.relative_to(ROOT)}, {n} lines.")
    table(PATH, "THE PATH TO THE FUNCTIONAL CONSTITUTION (the owner's ruling of 6 Nov: the loop decides acts by the region rows)")
    if "--beside" in argv:
        table(BESIDE, "BESIDE THE PATH (the testing units, the words module's fixes, the optional evidence)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
