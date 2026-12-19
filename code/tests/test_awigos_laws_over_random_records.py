# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (four laws of the gate checked over many generated records of the gate's own
# scratch world, the time of one decision over a candidate copy, printed). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""tests/test_awigos_laws_over_random_records.py - AWIG-LT1: the laws of the gate over many records.

design/79 section 5.0 (a rule is an allowed region; the default is no, L4; in force from its decision row to its end row; the gate's reading gate(a, t)) and L10 (a row's place is its line position).
A record is made by tools/gate_loop through the one definition (rs.encode, then loop.Record); this module writes no reader of its own. The seeds are a fixed list written below, never the clock.

  TWO FAMILIES OF RECORD: AFTER THE CUT (the world births the cut, recording-office, so every generated row lies after it: the regime of section 5.0, a rule is in force by its decision row) and NO CUT (every
  row lies before it, so the loop also reads an undecided rule with scope rows as an ASSERTED rule). The four laws are exact over the first; over the second (a) and (b) hold and (c) and (d) differ on seeds
  that are LISTED and pinned by a test, each difference a rule that has no decision row.
  TestTheFourLaws        (a) ADD A RULE: no ALLOW becomes REFUSE.  (b) END A RULE: no act before the end row changes, no REFUSE after it becomes ALLOW.
                         (c) A ROW AFTER AN ACT: the act's verdict (and cite) is the same on the record cut just before the act's line.
                         (d) THE PAPER'S LINE: gate_plain(act, marks, line), written below from section 5.0 only, equals the loop on the verdict and on the class (form or membership); the cite is compared apart.
  TestThePlants          each law turned on a copy of the loop (or of gate_plain), red with the seed named; the unturned copy is green (the laws can fail).
  TestTheTimeOfOneDecision  the time of one decision over the candidate copy named by AWIGOS_LT1_COPY, printed; NO pass mark; unset = printed and passes.
  TestTheFence           rule 11 grep over the unit's files; the suite_classes entry once each.
A FAULT a law finds is LISTED with its seed and its record and never smoothed: the law and the generator stay as written.
"""
import collections
import importlib.util
import os
import random
import re
import statistics
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LOOP_PATH = os.path.join(REPO, "tools", "constitution", "loop.py")
SCEN_PATH = os.path.join(REPO, "tools", "constitution", "scenarios.py")
COPY_ENV = "AWIGOS_LT1_COPY"
PRINT_ENV = "AWIGOS_MB1_LAW_VERDICTS"          # the file the printing of the verdict lines is written to, when the environment names one (AWIG-MB1 part A)

from tools.constitution import scenarios as sc
loop = sc.loop
rs = sc.rs
line_form = sc.line_form

# ---------------------------------------------------------------------------------------------------------------------------------- the fixed list and the sizes

SEEDS = (3, 7, 11, 19, 23, 31, 41, 47, 53, 61, 71, 79, 83, 97, 101, 109, 127, 131, 137, 149,
         157, 163, 173, 181, 191, 193, 197, 211, 223, 229, 233, 241, 251, 263, 271, 277, 281, 293, 307, 311)
N_GROUPS = 10          # the groups of rows in a record after the scratch world (a group: the rows that scope a rule, a decision row, an end row)
N_ACTS = 30            # the acts decided on each record
N_POINTS = 4           # the line positions asked besides the end of the record
RULES = ("R1", "R2", "R3", "R4", "R5", "R6", "R7")
ADDED = "R8"           # the rule the add-a-rule law adds: a name no generated group uses
AXES = loop.ACT_AXES
CHOICES = dict((ax, tuple(list(sc.CLASSES.get(ax, {})) + list(sc.LEAVES[ax]))) for ax in AXES)      # the things of an axis the scratch world declares: its classes, then its single things


CUT_NAME = "recording-office"      # the birth of this name is the cut, the oath row that ends installation (loop.Record.cut); the rows laid after it are after the installation


def world_rows(cut):
    """The scratch world up to its first scope row (the births, the regions, the existence parameter), the births of the rules the generator names beyond R1 to R3 and, when `cut`, the birth of the cut."""
    rows = sc.scratch_rows(retire=False)
    first = next(i for i, r in enumerate(rows) if isinstance(r["action"], line_form.Detailed) and r["action"].value == loop.SCOPE)
    rows = rows[:first] + [{"actor": sc.CREATOR, "action": sc.CREATE, "object": n} for n in RULES[3:] + (ADDED,)]
    return rows + ([{"actor": sc.CREATOR, "action": sc.CREATE, "object": CUT_NAME}] if cut else [])


WORLDS = {True: world_rows(True), False: world_rows(False)}       # the records AFTER THE CUT (the paper's regime: a rule is in force by a decision row), and the records with NO CUT (every row is before it)
END_TEXT = loop.end_detail(WORLDS[False])
FAMILIES = ((True, "after the cut"), (False, "no cut"))


def world_len(cut):
    return len(WORLDS[cut])


# ---------------------------------------------------------------------------------------------------------------------------------- the generator

def make_events(rng):
    """[(kind, rule, axis, class)] the rows of N_GROUPS groups laid after the world: kind scope (a class on an axis), decide, end. Groups: a rule scoped on all four axes and, mostly, decided; one axis re-scoped
    (then, half the time, decided); a lone decision row; a lone end row. Order is the draw's: a decision before any scope row, an end before any decision and a re-decision all occur."""
    events = []
    for _ in range(N_GROUPS):
        rule = rng.choice(RULES)
        x = rng.random()
        if x < 0.45:
            events += [("scope", rule, ax, rng.choice(CHOICES[ax])) for ax in AXES]
            if rng.random() < 0.85:
                events.append(("decide", rule, None, None))
        elif x < 0.65:
            ax = rng.choice(AXES)
            events.append(("scope", rule, ax, rng.choice(CHOICES[ax])))
            if rng.random() < 0.5:
                events.append(("decide", rule, None, None))
        elif x < 0.80:
            events.append(("decide", rule, None, None))
        else:
            events.append(("end", rule, None, None))
    return events


def added_events(rng):
    """The rule the add-a-rule law adds: ADDED scoped on all four axes and decided."""
    return [("scope", ADDED, ax, rng.choice(CHOICES[ax])) for ax in AXES] + [("decide", ADDED, None, None)]


def lay(events, cut=True):
    """-> (rows, marks): the world's rows and the events' rows after them (the row of an event is at the line position its place in the list gives, from 1, L10); marks = [(line position, kind, rule, axis, class)]."""
    rows, marks = list(WORLDS[cut]), []
    for kind, rule, ax, cls in events:
        if kind == "scope":
            rows.append({"actor": sc.CREATOR, "action": line_form.Detailed(loop.SCOPE, ax), "object": rule, "target": cls})
        elif kind == "decide":
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": rule, "target": rule})
        else:
            rows.append({"actor": sc.CREATOR, "action": loop.DECIDE, "object": line_form.Detailed(rule, END_TEXT), "target": rule})
        marks.append((len(rows), kind, rule, ax, cls))
    return rows, marks


def build(lp, rows):
    """-> the Record of `lp` (the loop, or a copy of it) over rows: the region store's encoder, then the loop's Record, as scenarios.scratch_record does."""
    table, lines = rs.encode(rows)
    return lp.Record(lines, table)


def region_things(ax, cls):
    """The things the scratch world puts in the class's region on the axis: the class itself and the members it declares."""
    return [cls] + list(sc.CLASSES.get(ax, {}).get(cls, ()))


def make_acts(rng, marks, n=N_ACTS):
    """[act dict, no `at`]: every other act is drawn from a rule's scope (a thing of its class on each axis), the rest uniformly over the axes' things; every ninth is broken (an unknown thing, an axis left
    out, an empty value, a key that is no axis): the form's refusals are part of the laws."""
    scoped = {}
    for _, kind, rule, ax, cls in marks:
        if kind == "scope":
            scoped.setdefault(rule, {})[ax] = cls
    names = sorted(scoped)
    acts = []
    for i in range(n):
        if names and i % 2 == 0:
            scope = scoped[rng.choice(names)]
            act = dict((ax, rng.choice(region_things(ax, scope[ax])) if ax in scope else rng.choice(CHOICES[ax])) for ax in AXES)
        else:
            act = dict((ax, rng.choice(CHOICES[ax])) for ax in AXES)
        if i % 9 == 8:
            how = rng.choice(("unknown", "missing", "empty", "key"))
            ax = rng.choice(AXES)
            if how == "unknown":
                act[ax] = "zed"
            elif how == "missing":
                del act[ax]
            elif how == "empty":
                act[ax] = ""
            else:
                act["colour"] = "red"
        acts.append(act)
    return acts


def ask(lp, rec, act, at):
    return lp.decide(dict(act, at=at), rec)


def show(events):
    return "; ".join("%s %s%s" % (k, r, " %s=%s" % (ax, c) if k == "scope" else "") for k, r, ax, c in events)


def positions(rng, lo, hi):
    """N_POINTS line positions between lo and hi, and hi itself, sorted, no repeat."""
    return sorted(set([hi] + [rng.randint(lo, hi) for _ in range(N_POINTS)]))


# ---------------------------------------------------------------------------------------------------------------------------------- the paper's gate, written plainly

THINGS = dict((ax, frozenset(CHOICES[ax])) for ax in AXES)


def gate_plain(act, marks, line, check_form=True):
    """gate(a, t) of design/79 section 5.0, written plainly from the paper and from the world's own declared classes: -> (verdict, class, cite).
    FORM FIRST (a coordinate left out or empty, a thing that is no thing of its axis, a coordinate that is no axis): REFUSE, class 'form'. THEN the rules in force at the line `t`: a rule is in force at t when its
    LATEST decision-or-end row before t is a decision row that stands after one of the rule's own scope rows (from its decision row to its end row, the end row included; a decision row before all its scope rows
    puts nothing in force); its scope is the latest scope row of each axis before that decision row. The point lies in the rule's allowed region when, on every axis, the rule names a class and the act's thing is that
    class or one of the things the world declares in it. ALLOW citing the rule whose first decision row is earliest; else REFUSE, cite L4. Two outputs."""
    if check_form:
        if any(k not in AXES and k != "at" for k in act):
            return "REFUSE", "form", "form"
        for ax in AXES:
            v = act.get(ax)
            if v is None or v == "" or v not in THINGS[ax]:
                return "REFUSE", "form", "form"
    holding = []
    for rule in RULES + (ADDED,):
        life = [(p, k) for p, k, r, _, _ in marks if r == rule and k in ("decide", "end") and p < line]
        scopes = [(p, ax, cls) for p, k, r, ax, cls in marks if r == rule and k == "scope"]
        if not life or life[-1][1] != "decide":
            continue
        decided = life[-1][0]
        if not any(p < decided for p, _, _ in scopes):
            continue
        scope = {}
        for p, ax, cls in scopes:
            if p < decided:
                scope[ax] = cls
        if all(ax in scope and (act.get(ax) in region_things(ax, scope[ax])) for ax in AXES):
            first = min(p for p, k, r, _, _ in marks if r == rule and k == "decide" and any(q < p for q, _, _ in scopes))
            holding.append((first, rule))
    if holding:
        return "ALLOW", "membership", min(holding)[1]
    return "REFUSE", "membership", "L4"


# ---------------------------------------------------------------------------------------------------------------------------------- the four laws; each returns (failures, statistics)

def law_added_rule(lp, cut=True):
    """(a) for a record and an added rule, no act that was ALLOW is REFUSE: the rule laid at the end of the record, and the rule laid between two groups; the act asked at the line after the longer record's last row."""
    fails, st = [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        added = added_events(random.Random(seed * 10 + 2))
        k = random.Random(seed * 10 + 4).randint(0, len(events))
        for how, longer in (("appended", events + added), ("laid at event %d" % k, events[:k] + added + events[k:])):
            rows_old, _ = lay(events, cut)
            rows_new, marks_new = lay(longer, cut)
            t = len(rows_new) + 1
            old, new = build(lp, rows_old), build(lp, rows_new)
            st["records"] += 2
            st["rows"] += len(rows_old) + len(rows_new)
            for act in make_acts(random.Random(seed * 10 + 3), marks_new):
                a, b = ask(lp, old, act, t), ask(lp, new, act, t)
                st["acts"] += 1
                st["allow before"] += a["verdict"] == "ALLOW"
                st["gained by the added rule"] += (a["verdict"], b["verdict"]) == ("REFUSE", "ALLOW")
                if (a["verdict"], b["verdict"]) == ("ALLOW", "REFUSE"):
                    fails.append("seed %d, rule %s %s: the act %r was ALLOW (cite %s), REFUSE after (cite %s); record: %s" % (seed, ADDED, how, act, a["cite"], b["cite"], show(longer)))
    return fails, st


def law_ended_rule(lp, cut=True):
    """(b) for a record and a rule ended by an existence-0 decision row at line N: no act asked at a line up to N changes (verdict and cite), and no act that was REFUSE at a line after N is ALLOW."""
    fails, st = [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        rng = random.Random(seed * 10 + 5)
        decided = sorted(set(r for k, r, _, _ in events if k == "decide")) or list(RULES)
        ended = events + [("end", rng.choice(decided), None, None)]
        rows_old, marks = lay(events, cut)
        rows_new, _ = lay(ended, cut)
        n = len(rows_new)                                  # the line position of the end row
        old, new = build(lp, rows_old), build(lp, rows_new)
        st["records"] += 2
        st["rows"] += len(rows_old) + len(rows_new)
        for act in make_acts(random.Random(seed * 10 + 3), marks):
            for at in positions(rng, world_len(cut) + 1, n):
                a, b = ask(lp, old, act, at), ask(lp, new, act, at)
                st["acts at or before the end row"] += 1
                if (a["verdict"], a["cite"]) != (b["verdict"], b["cite"]):
                    fails.append("seed %d, end row at line %d (%s): the act %r at line %d changed from %s %s to %s %s; record: %s" % (seed, n, ended[-1][1], act, at, a["verdict"], a["cite"], b["verdict"], b["cite"], show(ended)))
            for at in (n + 1, n + 3):
                a, b = ask(lp, old, act, at), ask(lp, new, act, at)
                st["acts after the end row"] += 1
                st["ALLOW before the end"] += a["verdict"] == "ALLOW"
                st["ALLOW turned REFUSE by the end"] += (a["verdict"], b["verdict"]) == ("ALLOW", "REFUSE")
                if (a["verdict"], b["verdict"]) == ("REFUSE", "ALLOW"):
                    fails.append("seed %d, end row at line %d (%s): the act %r at line %d was REFUSE (cite %s), ALLOW after the end (cite %s); record: %s" % (seed, n, ended[-1][1], act, at, a["cite"], b["cite"], show(ended)))
    return fails, st


def law_row_after_an_act(lp, cut=True):
    """(c) a row after an act's line leaves its verdict (and cite): the act asked at line L on the whole record equals the act asked at L on the record cut after the row AT line L, so that every row
    that differs lies at a line greater than L. (The row AT line L is not a row after it; what that row does is law_row_at_the_acts_line.)
    -> ([(text, rule)], statistics): a failure carries the rule the loop cites when that rule has no decision row up to L (an ASSERTED rule), else None."""
    fails, st = [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        rows, marks = lay(events, cut)
        full = build(lp, rows)
        rng = random.Random(seed * 10 + 6)
        acts = make_acts(random.Random(seed * 10 + 3), marks)
        st["records"] += 1
        for line in positions(rng, world_len(cut) + 1, len(rows)):
            shorter = build(lp, rows[:line])
            st["records"] += 1
            st["rows after the act"] += len(rows) - line
            for act in acts:
                a, b = ask(lp, full, act, line), ask(lp, shorter, act, line)
                st["acts"] += 1
                st["ALLOW"] += a["verdict"] == "ALLOW"
                if (a["verdict"], a["cite"]) != (b["verdict"], b["cite"]):
                    undecided = [c for c in (a["cite"], b["cite"]) if c in RULES + (ADDED,) and not any(p <= line and k == "decide" and r == c for p, k, r, _, _ in marks)]
                    fails.append(("seed %d, line %d: the act %r is %s %s on the whole record and %s %s on the %d rows up to its line; record: %s" % (seed, line, act, a["verdict"], a["cite"], b["verdict"], b["cite"], line, show(events)),
                                  undecided[0] if undecided else None))
    return fails, st


def law_row_at_the_acts_line(lp, cut=True):
    """The row AT the act's own line: the act asked at line L on the rows before L, against the same act on the rows up to and including L. -> ([(text, rule)], statistics): the differences, each with the rule the
    loop cites on the longer record when that rule has no decision row up to L (an ASSERTED rule: region rows, no decision row), else None."""
    diffs, st = [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        rows, marks = lay(events, cut)
        rng = random.Random(seed * 10 + 6)
        acts = make_acts(random.Random(seed * 10 + 3), marks)
        for line in positions(rng, world_len(cut) + 1, len(rows)):
            before, upto = build(lp, rows[:line - 1]), build(lp, rows[:line])
            for act in acts:
                a, b = ask(lp, before, act, line), ask(lp, upto, act, line)
                st["acts"] += 1
                if (a["verdict"], a["cite"]) != (b["verdict"], b["cite"]):
                    undecided = [c for c in (a["cite"], b["cite"]) if c in RULES + (ADDED,) and not any(p <= line and k == "decide" and r == c for p, k, r, _, _ in marks)]
                    diffs.append(("seed %d, line %d: the act %r is %s %s before the row at its line and %s %s with it; record: %s" % (seed, line, act, a["verdict"], a["cite"], b["verdict"], b["cite"], show(events)),
                                  undecided[0] if undecided else None))
    return diffs, st


def law_the_papers_line(lp, plain=gate_plain, cut=True):
    """(d) gate_plain equals the loop at every act and line: -> (verdict differences, class differences, cite differences, statistics); the three are compared apart. A difference is (text, rule): the rule the loop
    cites when it has no decision row before the line (an ASSERTED rule), else None."""
    verdicts, classes, cites, st = [], [], [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        rows, marks = lay(events, cut)
        rec = build(lp, rows)
        rng = random.Random(seed * 10 + 7)
        st["records"] += 1
        st["rows"] += len(rows)
        for act in make_acts(random.Random(seed * 10 + 3), marks):
            for at in positions(rng, world_len(cut) + 1, len(rows) + 1):
                v = ask(lp, rec, act, at)
                verdict, klass, cite = plain(act, marks, at)
                got = "form" if v["by"] == "form" else "membership"
                undecided = v["cite"] if v["cite"] in RULES + (ADDED,) and not any(p < at and k == "decide" and r == v["cite"] for p, k, r, _, _ in marks) else None
                where = "seed %d, line %d: the act %r; record: %s" % (seed, at, act, show(events))
                st["acts"] += 1
                st["ALLOW"] += v["verdict"] == "ALLOW"
                st["refused by form"] += got == "form"
                if v["verdict"] != verdict:
                    verdicts.append(("%s: the loop says %s, gate_plain says %s" % (where, v["verdict"], verdict), undecided))
                if got != klass:
                    classes.append(("%s: the loop reads it by %s, gate_plain by %s" % (where, got, klass), undecided))
                if klass == "form":
                    same = v["cite"].startswith("form:") and cite == "form"
                else:
                    same = v["cite"] == cite
                st["cites compared"] += 1
                if not same:
                    cites.append(("%s: the loop cites %s, gate_plain cites %s" % (where, v["cite"], cite), undecided))
    return verdicts, classes, cites, st


def lines_of(st):
    return ["    %-34s %d" % (k, st[k]) for k in sorted(st)]


def seeds_of(items):
    """The seeds named by a list of failure texts or (text, rule) pairs, sorted."""
    return tuple(sorted(set(int(re.match(r"seed (\d+)", t if isinstance(t, str) else t[0]).group(1)) for t in items)))


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-MB1 part A: case 7 of the ruling of 13 Nov, and the printing of the verdict lines

WIDEN = ("actor", "workforce", "dan")          # the ONE holds row case 7 appends: dan put into the region of the class workforce on the actor axis (the scratch world's workforce holds itself, ann, eve, bob and cara)
SITE_MEMBER = "record.member(cls, coord, axis, at=at)"          # decide's member call: the plant gives it no line


def widened(rows, widen=WIDEN):
    """THE HELPER OF CASE 7: the rows with ONE holds row appended that widens a class: the thing put into the region of the class on the axis."""
    ax, cls, thing = widen
    return list(rows) + [{"actor": sc.CREATOR, "action": line_form.Detailed(rs.HOLDS, ax), "object": thing, "target": rs.region_name(ax, cls)}]


def law_a_late_holds_row_moves_no_verdict(lp, cut=True):
    """CASE 7 (the architect's ruling of 13 Nov on membership read at the act's line, M8): over the made records, every act decided at its line; then ONE holds row appended that widens a class; every act read again at its own
    line: every verdict line equal, byte for byte. The lines asked are law (d)'s, up to the line after the record's last row, which is the appended row's own line. -> (failures, statistics)."""
    fails, st = [], collections.Counter()
    for seed in SEEDS:
        events = make_events(random.Random(seed * 10 + 1))
        rows, marks = lay(events, cut)
        old, new = build(lp, rows), build(lp, widened(rows))
        rng = random.Random(seed * 10 + 7)
        st["records"] += 2
        for act in make_acts(random.Random(seed * 10 + 3), marks):
            for at in positions(rng, world_len(cut) + 1, len(rows) + 1):
                a, b = lp.verdict_line(ask(lp, old, act, at)), lp.verdict_line(ask(lp, new, act, at))
                st["acts"] += 1
                st["acts of the widened thing"] += act.get(WIDEN[0]) == WIDEN[2]
                if a != b:
                    fails.append("seed %d, line %d: the act %r reads %s before the row and %s with it appended; record: %s" % (seed, at, act, a, b, show(events)))
    return fails, st


class Recording(object):
    """The loop with each decision kept as one text line (the act with its line, then its verdict line): the printing of the law tests' verdict lines (the plan's A0 (2)); every other name is the loop's."""

    def __init__(self, lp):
        self.lp, self.lines = lp, []

    def __getattr__(self, name):
        return getattr(self.lp, name)

    def decide(self, act, rec, rows=None):
        v = self.lp.decide(act, rec, rows)
        self.lines.append("%s\t%s" % (",".join("%s=%s" % (k, act[k]) for k in sorted(act)), self.lp.verdict_line(v)))
        return v


def verdict_lines(lp=loop):
    """THE PRINTING: the verdict line of every act law (d) decides on the made records (each seed's record, each act at each of its lines), family by family, in the order decided. The text the plan compares before and after."""
    out = []
    for cut, fam in FAMILIES:
        rec = Recording(lp)
        law_the_papers_line(rec, cut=cut)
        out += ["%s\t%s" % (fam, ln) for ln in rec.lines]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def mutated_loop(old, new, workdir):
    """A copy of loop.py with ONE literal replaced (exactly once), loaded as its own module; the copy reads the words and the store by the real repository path."""
    src = read(LOOP_PATH)
    assert src.count(old) == 1, "the plant site %r is found %d times" % (old, src.count(old))
    src = src.replace(old, new)
    anchor = "REPO = os.path.dirname(os.path.dirname(HERE))"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "REPO = %r" % REPO)
    path = os.path.join(workdir, "loop_planted_lt1.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)
    spec = importlib.util.spec_from_file_location("tools.constitution.loop_planted_lt1_%d" % (abs(hash(old)) % 10 ** 8), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SITE_RULES = "    for rule in record.rules:\n        if not record.in_force(rule, at):"
SITE_END = "            self._ifr[key] = rq.in_force(self.rows.get(rule, ()), at, self.cut)  # PLANT-3-SITE"
SITE_AT = '    at = act["at"] if act.get("at") is not None else record.next_position()'


# ---------------------------------------------------------------------------------------------------------------------------------- the tests

LISTED_NO_CUT = (79, 83, 307)          # the seeds on which, in a record with NO CUT, the loop and gate_plain differ (read from LAWS.txt)
LISTED_C_NO_CUT = (61, 79)             # the seeds on which, in a record with NO CUT, a row after an act's line moves that act's verdict


class TestTheFourLaws(unittest.TestCase):
    def test_the_seed_list_is_fixed_and_the_worlds_are_the_scratch_world(self):
        self.assertEqual(len(SEEDS), 40)
        self.assertEqual(len(set(SEEDS)), 40)
        self.assertEqual(world_len(False), 65 + len(RULES[3:]) + 1)
        self.assertEqual(world_len(True), world_len(False) + 1)
        for cut, _ in FAMILIES:
            rec = build(loop, lay([], cut)[0])
            self.assertEqual(rec.rules, [])
            self.assertEqual(rec.cut, world_len(cut) if cut else None)

    def test_a_law_a_rule_added_never_turns_an_ALLOW_to_REFUSE(self):
        for cut, name in FAMILIES:
            with self.subTest(name):
                fails, st = law_added_rule(loop, cut)
                self.assertEqual(fails, [], "\n".join(fails[:5]))
                self.assertGreater(st["allow before"], 0)                              # the law is not vacuous: acts were ALLOW before the rule came
                self.assertGreater(st["gained by the added rule"], 0)                  # and the added rule did allow acts the record refused

    def test_b_law_a_rule_ended_changes_no_act_before_its_end_row_and_lets_no_REFUSE_through_after_it(self):
        for cut, name in FAMILIES:
            with self.subTest(name):
                fails, st = law_ended_rule(loop, cut)
                self.assertEqual(fails, [], "\n".join(fails[:5]))
                self.assertGreater(st["ALLOW turned REFUSE by the end"], 0)            # the end bites: some act the rule allowed is refused after it

    def test_c_law_a_row_after_an_acts_line_leaves_the_acts_verdict_after_the_cut(self):
        fails, st = law_row_after_an_act(loop, True)
        self.assertEqual(fails, [], "\n".join(t for t, _ in fails[:5]))
        self.assertGreater(st["ALLOW"], 0)

    def test_c_listed_with_no_cut_a_row_after_an_acts_line_moves_its_verdict_only_by_an_asserted_rule(self):
        """LISTED, NOT SMOOTHED. An asserted rule is in force from its LAST region row (region_query.in_force, ruling 5), so a scope row laid AFTER an act's line moves the start of force past that line: the
        act's verdict changes retroactively. It needs a record with no cut (before a cut, every row is before it); after the cut an undecided rule is never in force and the law holds (above)."""
        fails, _ = law_row_after_an_act(loop, False)
        self.assertTrue(fails)
        self.assertEqual([t for t, rule in fails if rule is None], [], "a failure that is not an asserted rule")
        self.assertEqual(seeds_of(fails), LISTED_C_NO_CUT)

    def test_c_the_row_at_the_acts_own_line_moves_nothing_after_the_cut(self):
        diffs, st = law_row_at_the_acts_line(loop, True)
        self.assertEqual(diffs, [], "\n".join(t for t, _ in diffs[:5]))
        self.assertGreater(st["acts"], 0)

    def test_c_listed_with_no_cut_the_row_at_the_acts_own_line_moves_the_verdict_only_by_an_asserted_rule(self):
        """LISTED, NOT SMOOTHED. An asserted rule (region rows, no decision row, before the cut) is in force from its last region row INCLUDED (region_query.in_force, ruling 5, board :9790 (5)); a decided
        rule is in force from the line AFTER its decision row. So in a record with no cut the last scope row of an undecided rule, laid at the act's own line, moves that act's verdict."""
        diffs, _ = law_row_at_the_acts_line(loop, False)
        self.assertTrue(diffs)
        self.assertEqual([t for t, rule in diffs if rule is None], [], "a difference that is not an asserted rule")

    def test_d_law_the_papers_line_equals_the_loop_on_the_verdict_and_on_the_class_after_the_cut(self):
        verdicts, classes, _, st = law_the_papers_line(loop)
        self.assertEqual(verdicts, [], "\n".join(t for t, _ in verdicts[:5]))
        self.assertEqual(classes, [], "\n".join(t for t, _ in classes[:5]))
        self.assertGreater(st["ALLOW"], 0)
        self.assertGreater(st["refused by form"], 0)

    def test_d_law_the_cite_is_compared_apart_after_the_cut(self):
        _, _, cites, st = law_the_papers_line(loop)
        self.assertEqual(cites, [], "\n".join(t for t, _ in cites[:5]))
        self.assertGreater(st["cites compared"], 0)

    def test_d_listed_with_no_cut_the_papers_line_and_the_loop_differ_only_where_the_loop_reads_an_asserted_rule(self):
        """LISTED, NOT SMOOTHED. design/79 section 5.0 puts a rule in force by its decision row. A rule with scope rows, no decision row and no cut is, to the loop, an ASSERTED rule (the creator's assertion,
        section 4 step 4; region_query.in_force, ruling 5), in force from its last scope row to its end row. gate_plain, written from section 5.0, has no such rule. The seeds are LISTED_NO_CUT; every
        difference cites a rule that has no decision row before the line, on the verdict, and the class never differs."""
        verdicts, classes, cites, _ = law_the_papers_line(loop, cut=False)
        self.assertTrue(verdicts)
        self.assertEqual(classes, [])
        for item in verdicts + cites:
            self.assertIsNotNone(item[1], item[0])
        self.assertEqual(seeds_of(verdicts + cites), LISTED_NO_CUT)

    def test_two_runs_of_every_law_are_equal(self):
        self.assertEqual(law_added_rule(loop), law_added_rule(loop))
        self.assertEqual(law_the_papers_line(loop), law_the_papers_line(loop))
        self.assertEqual(law_the_papers_line(loop, cut=False), law_the_papers_line(loop, cut=False))

    def test_z_the_report_is_printed_for_the_evidence_file(self):
        print("LAWS over %d seeds (%s ... %s); a record = the scratch world (%d rows after the cut, %d with no cut) + %d groups of rows; %d acts decided on each" % (
            len(SEEDS), SEEDS[0], SEEDS[-1], world_len(True), world_len(False), N_GROUPS, N_ACTS))
        print("  the paper: design/79 section 5.0 and L4, L10; the loop: tools/constitution/loop.py decide(act, record)")
        for cut, fam in FAMILIES:
            print("RECORDS %s" % fam.upper())
            for name, law in (("(a) a rule added: no ALLOW becomes REFUSE", law_added_rule), ("(b) a rule ended: no act before the end row changes, no REFUSE becomes ALLOW", law_ended_rule),
                              ("(c) a row after an act's line leaves its verdict and cite (a failure is listed with its seed)", law_row_after_an_act)):
                fails, st = law(loop, cut)
                print(" " + name)
                print("\n".join(lines_of(st)))
                print("    %-34s %s" % ("failing seeds", seeds_of(fails) or "none"))
            diffs, st = law_row_at_the_acts_line(loop, cut)
            print(" (c') the row AT the act's own line moves the verdict (listed apart)")
            print("\n".join(lines_of(st)))
            print("    %-34s %d" % ("verdicts moved", len(diffs)))
            print("    %-34s %d" % ("of them by an asserted rule", sum(1 for _, r in diffs if r)))
            print("    %-34s %s" % ("seeds", seeds_of(diffs) or "none"))
            verdicts, classes, cites, st = law_the_papers_line(loop, cut=cut)
            print(" (d) gate_plain(act, rules, line) equals the loop: verdict and class compared apart from the cite")
            print("\n".join(lines_of(st)))
            for label, items in (("verdict differences", verdicts), ("class differences", classes), ("cite differences (apart)", cites)):
                print("    %-34s %d (of them by an asserted rule: %d)" % (label, len(items), sum(1 for _, r in items if r)))
            print("    %-34s %s" % ("seeds that differ", seeds_of(verdicts + classes + cites) or "none"))
            for text, _ in (verdicts + cites)[:2]:
                print("    e.g. " + text)


class TestCase7ALateHoldsRowMovesNoVerdict(unittest.TestCase):
    """AWIG-MB1 part A: the ruling's case 7 (the law test that was missing) and its plant (case 8, made on a copy of the loop the module's own way); the printing of the verdict lines for the plan's compare."""

    def test_case_7_every_verdict_line_is_equal_when_one_holds_row_that_widens_a_class_is_appended(self):
        for cut, name in FAMILIES:
            with self.subTest(name):
                fails, st = law_a_late_holds_row_moves_no_verdict(loop, cut)
                self.assertEqual(fails, [], "\n".join(fails[:5]))
                self.assertGreater(st["acts of the widened thing"], 0)                 # the widened thing is asked about: the law is not vacuous

    def test_case_8_the_plant_the_member_call_given_no_line_turns_case_7_red(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop(SITE_MEMBER, "record.member(cls, coord, axis)", d)
            fails, _ = law_a_late_holds_row_moves_no_verdict(m)
            self.assertTrue(fails)
            self.assertTrue(fails[0].startswith("seed "), fails[0])
            self.assertIn("dan", " ".join(fails))

    def test_the_printing_names_every_act_law_d_decides_and_writes_the_file_the_environment_names(self):
        text = verdict_lines()
        lines = text.rstrip("\n").split("\n")
        self.assertEqual(len(lines), sum(law_the_papers_line(loop, cut=cut)[3]["acts"] for cut, _ in FAMILIES))
        self.assertTrue(all(ln.split("\t")[2].split(" ")[0] in ("ALLOW", "REFUSE") for ln in lines))
        out = os.environ.get(PRINT_ENV)
        if out:
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(text)


class TestThePlants(unittest.TestCase):
    def test_the_unturned_copy_is_green_on_every_law(self):
        with tempfile.TemporaryDirectory() as d:
            same = mutated_loop(SITE_END, SITE_END, d)
            self.assertEqual(law_added_rule(same)[0], [])
            self.assertEqual(law_ended_rule(same)[0], [])
            self.assertEqual(law_row_after_an_act(same, True)[0], [])
            v, c, k, _ = law_the_papers_line(same)
            self.assertEqual((v, c, k), ([], [], []))

    def test_plant_1_an_added_rule_shadows_the_earlier_ones_the_added_rule_law_is_red_with_the_seed_named(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop(SITE_RULES, "    for rule in record.rules[-1:]:\n        if not record.in_force(rule, at):", d)
            fails, _ = law_added_rule(m)
            self.assertTrue(fails)
            self.assertTrue(fails[0].startswith("seed "), fails[0])
            self.assertIn("was ALLOW", fails[0])

    def test_plant_2_an_end_read_as_a_decision_row_the_ended_rule_law_is_red_with_the_seed_named(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop(SITE_END, "            self._ifr[key] = rq.in_force([(p, rq.IF_DECIDE if k == rq.IF_RETIRE else k) for p, k in self.rows.get(rule, ())], at, self.cut)", d)
            fails, _ = law_ended_rule(m)
            self.assertTrue(fails)
            self.assertTrue(fails[0].startswith("seed "), fails[0])
            self.assertIn("ALLOW after the end", " ".join(fails))

    def test_plant_3_a_verdict_that_reads_the_end_of_the_record_not_the_acts_line_the_row_after_an_act_law_is_red(self):
        with tempfile.TemporaryDirectory() as d:
            m = mutated_loop(SITE_AT, "    at = record.next_position()", d)
            fails, _ = law_row_after_an_act(m)
            self.assertTrue(fails)
            self.assertTrue(fails[0][0].startswith("seed "), fails[0][0])

    def test_plant_4_a_gate_plain_that_skips_the_form_the_papers_line_law_is_red_on_the_verdict_and_the_class(self):
        def skips_the_form(act, marks, line):
            return gate_plain(act, marks, line, check_form=False)
        verdicts, classes, _, _ = law_the_papers_line(loop, skips_the_form)
        self.assertTrue(verdicts)
        self.assertTrue(classes)
        self.assertTrue(verdicts[0][0].startswith("seed "), verdicts[0][0])


class TestTheTimeOfOneDecision(unittest.TestCase):
    """The time of ONE decision over the newest candidate copy. NO pass mark: nothing here compares a time to a number; the seconds are printed."""

    def test_the_time_of_one_decision_over_the_copy_is_printed(self):
        d = os.environ.get(COPY_ENV)
        if not d:
            print("TIME: %s is unset, no time taken (set it to the folder holding candidate-founding.lines and candidate-names.tsv)" % COPY_ENV)
            return
        t0 = time.perf_counter()
        cp = sc.Copy(d)
        loaded = time.perf_counter() - t0
        rec = cp.base
        at = rec.next_position()
        act, tried = None, 0
        for rule in rec.rules:
            scope = rec.scope_at(rule, at)
            if not scope or not all(ax in scope for ax in AXES):
                continue
            pick = dict((ax, sorted(rec.query.sets.get(ax, {}).get(scope[ax], ()))) for ax in scope)          # a thing of each class the rule names (the situation axes it names too)
            if not all(pick.values()):
                continue
            tried += 1
            cand = dict((ax, pick[ax][0]) for ax in scope)
            if loop.decide(cand, rec)["verdict"] == "ALLOW":
                act = cand
                break
        if act is None:
            act = dict((ax, sorted(rec.things(ax))[0]) for ax in AXES)
        shut = dict((ax, sorted(rec.things(ax))[-1]) for ax in AXES)
        broken = dict(act, actor="zed")
        print("TIME: copy %s: %d rows, %d rules, loaded in %.3f s (not a decision)" % (d, len(cp.lines), len(rec.rules), loaded))
        print("TIME: the act, built from the first rule whose region it lies in (%d rules tried): %r" % (tried, act))
        for label, a in (("an ALLOW decision", act), ("a REFUSE decision (the last thing of each axis)", shut), ("a refusal by form", broken)):
            first = time.perf_counter()
            v = loop.decide(a, rec)
            first = time.perf_counter() - first
            runs = []
            for _ in range(30):
                t = time.perf_counter()
                loop.decide(a, rec)
                runs.append(time.perf_counter() - t)
            print("TIME: %s: %s cite %s; the first call %.6f s; then 30 calls min %.6f s median %.6f s max %.6f s; no pass mark" % (label, v["verdict"], v["cite"], first, min(runs), statistics.median(runs), max(runs)))
            self.assertIn(v["verdict"], ("ALLOW", "REFUSE"))


class TestTheFence(unittest.TestCase):
    NEW = ("tests/test_awigos_laws_over_random_records.py", "tools/test/closeline.py", "tests/test_awigos_closeline.py")

    def test_rule_11_the_grep_over_the_unit_files_prints_nothing(self):
        pat = re.compile(r"^\s*def _*(is_)?(member|box|dot|inside|holds|contains|within|nested)")
        for rel in self.NEW:
            hits = [n for n, ln in enumerate(read(os.path.join(REPO, rel)).split("\n"), 1) if pat.match(ln)]
            self.assertEqual(hits, [], rel)

    def test_the_old_project_name_and_the_session_folder_path_are_not_held(self):
        word = re.compile("gov" + "[-_]?" + "os", re.I)
        for rel in self.NEW:
            self.assertIsNone(word.search(read(os.path.join(REPO, rel))), rel)

    def test_suite_classes_names_each_new_module_once_tree_bound(self):
        text = read(os.path.join(HERE, "suite_classes.py"))
        for mod, binding in (("test_awigos_laws_over_random_records", "tools/constitution/loop.py"), ("test_awigos_closeline", "tools/test/closeline.py")):
            self.assertEqual(text.count('"%s": (TREE_BOUND, \'%s\'),' % (mod, binding)), 1, mod)
            self.assertEqual(text.count('"%s"' % mod), 1, mod)


if __name__ == "__main__":
    unittest.main()
