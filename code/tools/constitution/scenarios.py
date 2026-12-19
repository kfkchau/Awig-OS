#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader that writes the scratch set of allowed regions the decision loop is first run over,
# reads the rows of the two scenario files as proposed acts, and prints each act's decision beside the answer written for it; it opens no file of the record, writes no row of a record and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""scenarios.py - THE SCRATCH REGION SET AND THE SCENARIO FILES FOR tools/gate_loop/loop.py (AWIG-GL1).

    python3 tools/gate_loop/scenarios.py --scratch [--write PATH]      the first run: the scratch set's cases decided, each beside the answer the design's text gives (DECISIONS text written when a path is given)
    python3 tools/gate_loop/scenarios.py --second [--write DIR]         the second run: every act of the three scenario files decided over build (c1)'s regions (SECOND-RUN.txt, DIFFERENCES.tsv, LISTED-APART.tsv)
    python3 tools/gate_loop/scenarios.py --files                        the rows of the two scenario files read as acts; the rows that cannot be listed with why (no decision here)
    python3 tools/gate_loop/scenarios.py --second --copy DIR [--write DIR2]   the second run with every region in force read from the ROWS of a candidate copy (DIR holds candidate-founding.lines, candidate-names.tsv, blobs/), never from the side file

THE SCRATCH SET is design/79 v0.35 section 5.0's example, written as rows in the form of the region store (a region row with its holds rows) and the loop's three acts (scope, decide, retire): the workforce
may read the policy document (R1); only the executives may edit it (R2), the executives being the workforce less the non-executive staff, stored as the class; a third rule (R3, the interns may read the
handbook) is decided and then retired by a later row. The cases are the example's acts, the answers the design's text gives (a read by staff is allowed; a non-executive's edit is in no region and is
refused; a non-executive in a third class is still one point, a member of the first region's set and not of the second), and the acts that turn on form and on line position.
"""
import sys

sys.dont_write_bytecode = True

import importlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
METHOD = os.path.join(REPO, "planning", "method")
LIFECYCLE = os.path.join(METHOD, "AWIG-LIFECYCLE-SCENARIOS-v0.7-2026-12-05.tsv")                  # NOTE[SC7] v0.7 (archi's hand, 5 Dec 2026; the standing file, archi's marked line :13297): was AWIG-LIFECYCLE-SCENARIOS-v0.4-2026-11-08.tsv (NOTE[AC1] v0.4, archi, 8 Nov: one act for each of the 21 old operations no act exercised, the de-existence form; v0.3 stands as history)
MUST_NOT = os.path.join(METHOD, "AWIG-MUST-NOT-ACTS-v0.1-2026-11-02.tsv")
MORE = os.path.join(METHOD, "AWIG-THE-MORE-ACTS-v0.2-2026-11-07.tsv")                       # the third scenario file (mtr :9441): the acts the old could not decide
SIDE = os.path.join(METHOD, "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")                    # build (c1)'s side file: the rules as regions, read only

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import loop
from . import key_state_reader as ksr          # AWIG-SW6E PART 6, sitting 1: the state of a key (the product's reader); the two older kinds' readings (old_prior_act_readings.py, proof side) are loaded on use, in read_prior_axes
from . import derivation_reader as dr
rs = loop.rs
rq = loop.rq
line_form = loop.line_form
CREATOR, CREATE, TIME = rs.CREATOR, rs.CREATE, rs.TIME
ACT_KIND = "act"          # AWIG-SW6E PART III [M3]: the side tuple of an ALLOWED act's own row in a scenario's world: (act, actor, operation, object, target, 0); the row is laid by the act's own actor, never by the maker. [SW6E-LR-2] the sixth place holds, for an actor-making act that states a class, the class term (a string; 0 where the act states none)
KIND_WORD = "NS"          # [SW6E-LR-2] the copy's own word of a link into a kind class (the one word of a thing's class link; sw6e_comparison.KIND_WORD names the same word, and the test of LR-2 pins the two equal)
ACT_CLASS = "_act_class"          # [SW6E-LR-2] the private key that carries an actor-making act's class from extra_rows to the lay; no row leaves the lay with it

# ---------------------------------------------------------------------------------------------------------------------------------- the scratch set

CLASSES = {"actor": {"workforce": ["ann", "eve", "bob", "cara"], "executives": ["ann", "eve"], "reviewers": ["cara"], "interns": ["dan"]}}
LEAVES = {"actor": ["ann", "eve", "bob", "cara", "dan"], "operation": ["read", "edit", "publish"], "object": ["policy-document", "handbook"], "target": ["policy-document", "handbook"]}
SCOPES = {      # rule -> {axis: the class or the one thing the rule names}; every axis named
    "R1": {"actor": "workforce", "operation": "read", "object": "policy-document", "target": "policy-document"},
    "R2": {"actor": "executives", "operation": "edit", "object": "policy-document", "target": "policy-document"},
    "R3": {"actor": "interns", "operation": "read", "object": "handbook", "target": "handbook"},
}
AXIS_ORDER = ("actor", "operation", "object", "target")


def scratch_rows(retire=True):
    """The rows of the scratch record in order. Position of each row = its place in the list from 1 (L10)."""
    rows = [{"actor": CREATOR, "action": CREATE, "object": s} for s in rs.vw.SEEDS]
    rows += [{"actor": CREATOR, "action": CREATE, "object": a} for a in rs.ACTS + (loop.SCOPE, loop.DECIDE, loop.RETIRE)]
    names = []
    for ax in AXIS_ORDER:
        for t in list(CLASSES.get(ax, {})) + LEAVES.get(ax, []):
            if t not in names:
                names.append(t)
    rows += [{"actor": CREATOR, "action": CREATE, "object": n} for n in names + list(SCOPES)]
    for ax in AXIS_ORDER:
        for cls, members in CLASSES.get(ax, {}).items():        # a class is itself a thing; its region holds it and its members (the owner, 2 Nov 07:10)
            region = rs.region_name(ax, cls)
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.REGION, ax), "object": region, "target": cls})
            rows += [{"actor": CREATOR, "action": line_form.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + members]
        for t in LEAVES.get(ax, []):                            # a thing that is no class: a region of itself alone
            region = rs.region_name(ax, t)
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.REGION, ax), "object": region, "target": t})
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.HOLDS, ax), "object": t, "target": region})
    for rule, scope in SCOPES.items():
        rows += [{"actor": CREATOR, "action": line_form.Detailed(loop.SCOPE, ax), "object": rule, "target": scope[ax]} for ax in AXIS_ORDER]
    rows += [{"actor": CREATOR, "action": loop.DECIDE, "object": r, "target": r} for r in SCOPES]
    if retire:
        rows.append({"actor": CREATOR, "action": loop.DECIDE, "object": line_form.Detailed("R3", loop.end_detail(rows)), "target": "R3"})      # NOTE[RT1-S3] ruling 6: the end is ONE form, a decision row with the detail existence 0 (the parameter is born with the loop's acts above)
    return rows


def scratch_record(retire=True):
    """-> loop.Record over the scratch rows, encoded by the region store's own encoder and read back from the lines."""
    table, lines = rs.encode(scratch_rows(retire))
    return loop.Record(lines, table)


def positions(record):
    """{(rule, 'decide' | 'retire'): line position}, read from the record."""
    return dict(((rule, kind), pos) for rule, rows in record.life.items() for pos, kind in rows)


def scratch_cases(record):
    """[(case id, act, expected verdict, expected cite, what the design's text says)]: the answers are written here from design/79 section 5.0 and the loop never reads them."""
    p = positions(record)
    early = p[("R1", loop.DECIDE)]                       # the line of R1's decision row: no rule is in force on it
    mid = p[("R3", loop.RETIRE)]                         # the line of R3's retirement row: R3 is in force up to it
    def act(actor, op, obj, tgt=None, at=None):
        a = {"actor": actor, "operation": op, "object": obj, "target": obj if tgt is None else tgt}
        if at is not None:
            a["at"] = at
        return a
    return [
        ("S1", act("bob", "read", "policy-document"), "ALLOW", "R1", "staff may read the policy document"),
        ("S2", act("bob", "edit", "policy-document"), "REFUSE", "L4", "a non-executive's edit is a point in no allowed region"),
        ("S3", act("cara", "edit", "policy-document"), "REFUSE", "L4", "a non-executive in a third class is still one point, in the first region's set and not in the second"),
        ("S3b", act("cara", "read", "policy-document"), "ALLOW", "R1", "the same member of a third class reads: one point, the first region's set holds it"),
        ("S4", act("ann", "edit", "policy-document"), "ALLOW", "R2", "only executives may edit it"),
        ("S4b", act("ann", "read", "policy-document"), "ALLOW", "R1", "an executive is in the workforce and reads under the first rule: edit does not carry read, read does not carry edit"),
        ("S5", act("dan", "read", "handbook"), "REFUSE", "L4", "an act under the retired rule: R3 is not in force, no other region holds the point"),
        ("S5b", act("dan", "read", "handbook", at=mid), "ALLOW", "R3", "the same act at the line of R3's retirement row, while R3 is still in force"),
        ("S6", act("bob", "read", "policy-document", at=early), "REFUSE", "L4", "an act at the line of R1's decision row: the rule is not yet in force"),
        ("F1", {"actor": "bob", "operation": "read", "object": "policy-document"}, "REFUSE", "form:" + loop.MISSING, "a coordinate missing (no target): refused by form, by name, before any region is read"),
        ("F2", act("zed", "read", "policy-document"), "REFUSE", "form:" + loop.NOT_A_THING, "an actor that is no thing of the axis: refused by form"),
        ("F3", dict(act("bob", "read", "policy-document"), situation="ordinary"), "REFUSE", "form:" + loop.UNKNOWN_COORDINATE, "a coordinate named outside the interaction space: refused by form"),
    ]


def decisions_text(record=None):
    """The first run: one line per case, the loop's decision beside the answer the design's text gives; a final count. Deterministic."""
    record = record or scratch_record()
    out = ["# AWIG-GL1 first run over the scratch region set (design/79 v0.35 section 5.0, the policy document); line positions: %s" %
           ", ".join("%s %s at %d" % (r, k, v) for (r, k), v in sorted(positions(record).items(), key=lambda kv: kv[1])),
           "case\tact\texpected\texpected_cite\tverdict\tcite\tmatch\tdecision\tdesign_text"]
    bad = 0
    for cid, act, want, want_cite, why in scratch_cases(record):
        v = loop.decide(act, record)
        ok = v["verdict"] == want and v["cite"] == want_cite
        bad += 0 if ok else 1
        shown = ",".join("%s=%s" % (k, act[k]) for k in sorted(act))
        out.append("\t".join([cid, shown, want, want_cite, v["verdict"], v["cite"], "yes" if ok else "NO", loop.verdict_line(v), why]))
    out.append("# %d cases, %d differ" % (len(out) - 2, bad))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- the two scenario files

COLUMNS = ("lifecycle", "step", "actor", "operation", "object", "target", "details", "verdict", "cited", "facts_readable_after")


def read_scenario_file(path):
    """[dict] one per act row, in file order: the ten columns plus `file` and `row` (the file line number). The head line and the lines that start with the hash mark are skipped."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for n, ln in enumerate(fh.read().split("\n"), 1):
            if not ln.strip() or ln.startswith("#") or ln.startswith("lifecycle\t"):
                continue
            cells = ln.split("\t")
            cells += [""] * (len(COLUMNS) - len(cells))
            d = dict(zip(COLUMNS, cells))
            d["file"] = os.path.basename(path)
            d["row"] = n
            out.append(d)
    return out


def act_of(row):
    """-> (act dict, why): the row's actor, operation, object and target as the point (the details ride beside it), or (None, why) when a coordinate cell is empty."""
    empty = [k for k in loop.ACT_AXES if not row.get(k, "").strip()]
    if empty:
        return None, "the cell(s) %s of %s row %d are empty, so the act has no point" % (",".join(empty), row["file"], row["row"])
    return dict((k, row[k].strip()) for k in loop.ACT_AXES), ""


def read_acts(paths=(LIFECYCLE, MUST_NOT, MORE)):
    """-> (acts, unreadable): acts [(row, act dict)] in file order; unreadable [(row, why)]."""
    acts, bad = [], []
    for p in paths:
        for row in read_scenario_file(p):
            a, why = act_of(row)
            if a is None:
                bad.append((row, why))
            else:
                acts.append((row, a))
    return acts, bad


# ---------------------------------------------------------------------------------------------------------------------------------- the second run: the map applied

import glob
import re

CATS = ("human", "ai", "program", "system")
SAMPLE = {"human": "h1", "ai": "ag1", "program": "prog1", "system": "surv"}      # c1's sample actor of each category: a crafted member is born as its mirror on the actor axis
EXTERNAL_CLASS = "EXTERNAL-SENDERS"
UNCLASSED = "UNCLASSED"
COUNTERPARTY = "counterparty"
INSIDE_CLASSES = CATS          # an actor whose text states no distinction is decided once per inside class (human, ai, program, the system) and, in a must-not act, once more as a counterparty
FIRST_OP = "@FIRST-DECLARED"
MAPPED, UNDECLARED, KEYED, ASSERTED = "MAPPED", "UNDECLARED", "KEY", "ASSERTED"
CHECKER = "CHECKER"          # decided by the loop, listed apart: the file states the pair (the loop by region, the row checker at the write)
DECIDED_STATUS = (MAPPED, UNDECLARED, CHECKER)       # the loop is asked of these; only MAPPED acts are counted for stop (d); UNDECLARED, KEY and ASSERTED acts are listed apart


def evidence_dir():
    found = sorted(glob.glob(os.path.join(REPO, "planning", "evidence", "AWIG-GL1-*")))
    return found[0] if found else None


def map_paths():
    d = evidence_dir()
    sv1 = sorted(glob.glob(os.path.join(REPO, "planning", "evidence", "AWIG-SV1-PART-2A-*")))[:1]          # NOTE[SV1P2A] the tenth map lives in SV1 part 2A's own evidence folder and is read last: the must-not cases of survival as acts of a shed program (archi :10427)
    ac1 = sorted(glob.glob(os.path.join(REPO, "planning", "evidence", "AWIG-AC1-*")))[:1]          # NOTE[AC1] the eighth and ninth maps live in AC1's own evidence folder and are read last, in that order; the seven before them stay where they are
    return [os.path.join(d, n) for n in ("CELL-MAPPING.tsv", "CELL-MAPPING-2.tsv", "CELL-MAPPING-3.tsv", "CELL-MAPPING-4.tsv", "CELL-MAPPING-5.tsv", "CELL-MAPPING-6.tsv", "CELL-MAPPING-7.tsv")] + [os.path.join(a, n) for a in ac1 for n in ("CELL-MAPPING-8.tsv", "CELL-MAPPING-9.tsv")] + [os.path.join(a, "CELL-MAPPING-10.tsv") for a in sv1] + [os.path.join(d, "CELL-MAPPING-11.tsv"), os.path.join(d, "CELL-MAPPING-12.tsv")]       # read in this order; a later row replaces an earlier one of the same key; NOTE[SP4] the eleventh (lifecycle 2 alone) is read after the tenth, from the gate loop's own folder; NOTE[SC7] the twelfth (the standing file's class row and the cells of its changed steps) is read last of all, from the same folder


def parse_map(text):
    """[list of 7 cells]: the rows of a map text (the head line and the hash lines skipped)."""
    out = []
    for ln in text.split("\n"):
        if not ln.strip() or ln.startswith("#") or ln.startswith("row_kind\t"):
            continue
        c = ln.split("\t")
        if len(c) != 7:
            raise ValueError("a map row has %d cells, not 7: %r" % (len(c), ln[:80]))
        out.append(c)
    return out


def overlay(*texts):
    """{(row_kind, scenario, cell_or_step): row}: the maps in the order given, a later row with the same key REPLACING an earlier one (the second map supersedes the first where they differ)."""
    out = {}
    for t in texts:
        for r in parse_map(t):
            out[(r[0], r[1], r[2])] = r
    return out


def scenario_of(row):
    """The scenario key of a scenario-file row (the map's own): file letter + lifecycle; lifecycle M: one scenario per step; the more file one scenario. The file is read by its name's start, so a new version of a file keeps its letter."""
    name = row["file"]
    f = "L" if name.startswith("AWIG-LIFECYCLE") else ("N" if name.startswith("AWIG-MUST-NOT") else ("E" if name.startswith("AWIG-THE-MORE") else None))
    if f is None:
        raise ValueError("a scenario file of an unknown name: %r" % name)
    if row["lifecycle"] == "M":
        return "%sM.%s" % (f, row["step"])
    if f == "E":
        return "E.MORE"
    return "%s%02d" % (f, int(row["lifecycle"]))


def parse_packed(packed):
    """'actor=..;op=..;object=..;target=..;situation=inside | axis=value;axis=value' -> (dict of the four, {axis: outside value})."""
    head = packed.split(";", 4)
    f = dict(p.split("=", 1) for p in head[:4])
    sit = packed.split("situation=", 1)[1]
    outside = {} if sit == "inside" else dict(p.split("=", 1) for p in sit.split(";"))
    return f, outside


def left_axes():
    """NOTE[SW6E-B4A2] (mtr :13142) the situation axes that left the record: rules_as_regions.LEFT_AXES, IMPORTED and never copied (imported at the call: that module imports this one's neighbours)."""
    from . import rules_as_regions as c1
    return tuple(c1.LEFT_AXES)


def stated_check(axis):
    """NOTE[SW6E-B5C] a pair of a hand map that states a CHECK by coordinate (the shape of a check's axis, or a situation that the law's own text named and a CHECK row of archi now holds): no rule names one and no act carries one, so the pair is never laid as a scope and an act that states one is listed apart (WAITS_FOR_FORM)."""
    from . import rules_as_regions as c1
    return loop.is_check_axis(axis) or axis in c1.CHECK_WAIT_AXES or axis in c1.GONE_AXES


WAITS_FOR_FORM = "WAITS-FOR-THE-FORM"          # the status of an act whose map row states a check by coordinate: not decided here, listed apart with its reason (the decider reads the operation's own checks at the form)


def left_facts(mapping):
    """NOTE[SW6E-B4A2] [(kind, scenario, step, axis, value)] the facts of the maps that name an axis that LEFT the record, listed APART BY NAME and never carried: the effect rows of a rule whose scope names it ('rule'), the effect rows of a fact ('fact'), and the outside values that an act's situation states ('act'). Read from the maps; nothing is written."""
    left, out = left_axes(), []
    for key in sorted(mapping):
        r = mapping[key]
        if key[0] == "effect" and r[4] == "rule":
            for part in r[5].split(";"):
                ax, _, val = part.partition("=")
                if ax in left:
                    out.append(("rule", key[1], key[2], ax, val))
        elif key[0] == "rule":
            for part in r[4].split(";"):
                ax, _, val = part.partition("=")
                if ax in left:
                    out.append(("rule", key[1], key[2], ax, val))
        elif key[0] == "effect" and r[4] == "fact":
            ax, _, val = r[5].partition("=")
            if ax in left:
                out.append(("fact", key[1], key[2], ax, val))
        elif key[0] == "act" and "situation=" in r[3]:
            for ax, val in parse_packed(r[3])[1].items():
                if ax in left:
                    out.append(("act", key[1], key[2], ax, val))
    return out


def first_declared_operation(ops_side_path=None):
    """The first declared operation of the list: the term of the first row of the operations side file (read at the run)."""
    ops_side_path = ops_side_path or os.path.join(METHOD, "AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv")
    with open(ops_side_path, encoding="utf-8") as fh:
        for ln in fh:
            c = ln.split("\t")
            if not ln.startswith("#") and len(c) > 2 and not ln.startswith("id\t"):
                return c[1]
    raise ValueError("the operations side file holds no operation row")


def _index(side):
    """({(axis, member): [classes holding it]}, {axis: set of things with a region})."""
    held, things = {}, {}
    for kind, a, b, c, d, _ in side:
        if kind == "member":
            held.setdefault((b, c), []).append(a)
        if kind in ("thing", "class"):
            things.setdefault(b, set()).add(a)
    return held, things


def mirror_kind(cls):
    """The kind whose K-a (or K-z) a class's thing mirrors: OBJ.path -> path, TGT.channel+entity -> entity, RULES.ordinary and TGT.rules -> rule, ACTIVITIES -> activity."""
    if cls in ("RULES.ordinary", "TGT.rules"):
        return "rule"
    if cls in ("ACTIVITIES", "TGT.activities"):
        return "activity"
    body = cls.split(".", 1)[1]
    return body.split("+")[-1]


def unclassed_map(mapping):
    """{actor id: explicit list of variant labels or None}: the actor things whose text states no distinction (class UNCLASSED). None = the default: each inside class and, in a must-not act, a counterparty;
    a list (the token variants=human,ai,program) = exactly those, and no counterparty."""
    out = {}
    for k, r in mapping.items():
        if k[0] == "actor" and r[4].split(";")[0] == UNCLASSED:
            toks = dict(t.split("=", 1) for t in r[4].split(";")[1:] if "=" in t)
            out[r[3]] = toks["variants"].split(",") if "variants" in toks else None
    return out


def unclassed_bases(mapping):
    return set(unclassed_map(mapping))


def _sort_scope(scope):
    order = ("actor", "operation", "object", "target")
    return sorted(scope, key=lambda a: (order.index(a) if a in order else 9, a))


def rule_rows(rid, scope, cite, first_op, redecide=False):
    """The side rows of a rule (or of an amended scope of one): scope rows, outcome, cite, a decision row (the owner's rule-making region)."""
    out = [] if redecide else [("rule", rid, "-", "-", "-", 0)]
    for ax in _sort_scope(scope):
        out.append(("scope", rid, ax, first_op if scope[ax] == FIRST_OP else scope[ax], "-", 0))
    if not redecide:
        out += [("outcome", rid, "-", "allowed", "-", 0), ("cite", rid, "-", cite, "-", 0)]
    out.append(("decide", rid, "-", "-", "-", 0))
    return out


KIND_LINK_WORD = "nesting-link"          # AWIG-SW6E PART 4 SITTING 2d: the relation of a kind link and of a place link (rules_as_regions.py NESTING_LINK)


def birth_rows(side, mapping, first_op="CREATE-OP"):
    """-> [side row tuples] the creator's rows that birth every mapped thing, crafted actor, class and genesis rule of the map (not the KEY ones) in the scratch world, appended after c1's rows.
    A thing is born as a mirror of c1's things named in its row (MIRROR object=.. target=..: a region of itself and a member of every class that holds the mirror on the axis; a row of the older form
    names the kind's K-a, or K-z where the map says outside a view). A crafted actor is born as a mirror of c1's sample actor of its category; an actor in no category as a region of itself alone;
    a sender of the external tunnel a member of EXTERNAL-SENDERS only; an actor of no stated distinction once per inside class (and as a counterparty), with a class <id>@any that holds the variants."""
    held, things = _index(side)
    extra, born = [], set()

    def thing(name, axis):
        if name in things.get(axis, ()) or (name, axis) in born:
            return False
        born.add((name, axis))
        extra.append(("thing", name, axis, "-", "-", 0))
        return True

    def klass(name, axis):
        if name in things.get(axis, ()) or (name, axis) in born:
            return False
        born.add((name, axis))
        extra.append(("class", name, axis, "-", "-", 0))
        return True

    kind_link = dict((t[2], t[3]) for t in side if t[0] == "link" and t[1] == KIND_LINK_WORD and isinstance(t[3], str) and t[3].startswith(loop.KIND_CLASS_PREFIX))          # AWIG-SW6E PART 4 SITTING 2d (mtr :13531 (1)): a thing carries its ONE KIND as a link into a kind class (KD-1), not as a member row of the kind sets (OBJ.<k>, TGT.<k>); the kind of a kind is one link between two kind classes
    kind_up = dict((t[2], t[3]) for t in side if t[0] == "link" and t[1] == KIND_LINK_WORD and isinstance(t[2], str) and t[2].startswith(loop.KIND_CLASS_PREFIX) and isinstance(t[3], str) and t[3].startswith(loop.KIND_CLASS_PREFIX) and t[3] != loop.MARK)

    def kind_classes_of(mirror):
        out, k = [], kind_link.get(mirror)
        while k is not None and k not in out:
            out.append(k)
            k = kind_up.get(k)
        return out

    def member_of_mirror(name, axis, mirror):
        if mirror not in things.get(axis, ()):
            return
        listed = set()
        for cls in held.get((axis, mirror), ()):
            if mirror in cls:
                continue            # a class named for the mirror itself is the mirror's own
            listed.add(cls)
            extra.append(("member", cls, axis, name, "-", 0))
        for kc in kind_classes_of(mirror):          # the mirror's kind: the thing is a member of every class that lists its kind class, as the mirror is by its kind link (it was listed in each, before the kind links)
            for cls in held.get((axis, kc), ()):
                if cls not in listed and mirror not in cls:
                    listed.add(cls)
                    extra.append(("member", cls, axis, name, "-", 0))
        if axis == "actor" and mirror == SAMPLE["program"]:          # NOTE[SV1P1] mtr :10413: a crafted actor mirrored from the sample program is a member of the program class AND carries the mirror of the sample program's load row (it acts only while open, archi :10370)
            extra.append(("load", name, "-", "-", "-", 0))

    unclassed = unclassed_map(mapping)
    for key in sorted(k for k in mapping if k[0] == "actor"):
        r = mapping[key]
        aid, cat = r[3], r[4].split(";")[0]
        if aid in ("-", "KEY") or cat in ("KEY", "NO ACTOR", "existing thing"):
            continue
        if cat == UNCLASSED:
            labels = unclassed[aid] if unclassed[aid] is not None else list(INSIDE_CLASSES) + [COUNTERPARTY]
            variants = [(c, "%s@%s" % (aid, c)) for c in labels]
        else:
            variants = [(cat, aid)]
        for vcat, vid in variants:
            if not thing(vid, "actor"):
                continue
            if vcat in CATS:
                member_of_mirror(vid, "actor", SAMPLE[vcat])
            elif vcat.startswith("EXTERNAL-SENDERS"):
                extra.append(("member", EXTERNAL_CLASS, "actor", vid, "-", 0))
            for tok in r[4].split(";")[1:]:
                t, v = tok.split("=", 1)
                if t == "shed":          # NOTE[SV1P2A] a crafted program actor shed before its act: one row of the shed's word after its load row (archi :10427)
                    extra.append(("shed", vid, "-", "-", "-", 0))
                elif t == "made_by":
                    extra.append(("link", "made-by", v, vid, "-", 0))
                elif t == "nested_in":
                    klass(v, "actor")
                    extra.append(("member", v, "actor", vid, "-", 0))
        if cat == UNCLASSED:
            any_id = "%s@any" % aid
            klass(any_id, "actor")
            for vcat, vid in variants:
                if vcat in CATS:
                    extra.append(("member", any_id, "actor", vid, "-", 0))
    for key in sorted(k for k in mapping if k[0] == "thing"):
        r = mapping[key]
        tid, classes, born_text = r[3], [c.strip() for c in r[4].split(";")], r[5]
        if born_text.startswith("existing thing"):
            continue
        if "MIRROR" in born_text:
            tail = born_text.split("MIRROR", 1)[1]
            for axis in ("object", "target"):
                m = re.search(r"\b%s=([^\s;]+)" % axis, tail)
                if m and m.group(1) != "-":
                    thing(tid, axis)
                    for name in m.group(1).split(","):
                        member_of_mirror(tid, axis, name)
                elif m:
                    thing(tid, axis)
            continue
        outside = "-z" in born_text
        known = [c for c in classes if c and c != "?" and "." in c or c == "ACTIVITIES"]
        if not known or "?" in classes:
            thing(tid, "object")
            thing(tid, "target")
            continue
        for cls in known:
            axis = "target" if cls.startswith("TGT.") else "object"
            thing(tid, axis)
            k = mirror_kind(cls)
            member_of_mirror(tid, axis, k + ("-z" if outside and axis == "object" else "-a"))
    for key in sorted(k for k in mapping if k[0] == "class"):         # a class of the scenario's world: a class thing on its axis with its members linked
        r = mapping[key]
        cid, axis = r[3], r[4]
        klass(cid, axis)
        for m in [x for x in r[5].split(";") if x.strip()]:
            extra.append(("member", cid, axis, m.strip(), "-", 0))
    for key in sorted(k for k in mapping if k[0] == "rule"):        # a rule the scenario's world holds from its genesis: scope, outcome, cite, and a decision row (the owner's rule-making region)
        r = mapping[key]
        scope = dict(p.split("=", 1) for p in r[4].split(";") if p.split("=", 1)[0] not in left_axes() and not stated_check(p.split("=", 1)[0]))          # NOTE[SW6E-B4A2] a scope pair on an axis that left the record is listed apart (left_facts) and never carried
        cite = r[6].split("cite=", 1)[1].split(";")[0] if "cite=" in r[6] else "CAP-IS-LAW"
        extra += rule_rows(r[3], scope, cite, first_op)
    for key in sorted(k for k in mapping if k[0] == "operation" and k[1] != "*"):
        r = mapping[key]
        if r[4] == MAPPED and r[3] not in ("KEY", FIRST_OP):
            thing(r[3], "operation")
    return extra


def effects_index(mapping, first_op):
    """{(scenario, step): [side rows]}: what the carried-out act writes into the scratch record (design/79 section 5: on ALLOW the OS carries the operation out and records it). An effect row is a rule written
    (class_or_status 'rule', scope axis=value;.., a decision row follows) or a rule retired ('retire'). Applied when the act is ALLOWED, so the scenario's next steps see it."""
    def stepkey(k):
        return (k[1], [int(x) if x.isdigit() else x for x in k[2].split("#")[0].split(".")], k[2])
    out, seen = {}, set()
    for key in sorted((k for k in mapping if k[0] == "effect"), key=stepkey):
        r = mapping[key]
        scn, step = key[1], key[2].split("#")[0]
        if r[4] == "rule":
            scope = dict(p.split("=", 1) for p in r[5].split(";") if p.split("=", 1)[0] not in left_axes() and not stated_check(p.split("=", 1)[0]))          # NOTE[SW6E-B4A2] a scope pair on an axis that left the record is listed apart (left_facts) and never carried
            cite = r[6].split("cite=", 1)[1].split(";")[0] if "cite=" in r[6] else "CAP-IS-LAW"
            out.setdefault((scn, step), []).extend(rule_rows(r[3], scope, cite, first_op, redecide=(scn, r[3]) in seen))
            seen.add((scn, r[3]))
        elif r[4] == "retire":
            out.setdefault((scn, step), []).append(("retire", r[3], "-", "-", "-", 0))
    return out


def facts_index(mapping):
    """{(scenario, step): [(operation, {object ids}, situation axis, value)]}: what the carried-out act writes as a VALUE that later acts READ on a situation axis (lifecycle 2: the file's permission value,
    FS-LAW-PERM, T-B-026). A fact effect row: maps_to the operation, born axis=value, note objects=<class id> (the members of the class row of that id). Later facts override earlier ones for the same operation and object."""
    members = {}
    for k, r in mapping.items():
        if k[0] == "class":
            members.setdefault(r[3], set()).update(m.strip() for m in r[5].split(";") if m.strip())
    out = {}
    for key in sorted((k for k in mapping if k[0] == "effect" and mapping[k][4] == "fact"), key=lambda k: (k[1], k[2])):
        r = mapping[key]
        ax, val = r[5].split("=", 1)
        if ax in left_axes():
            continue          # NOTE[SW6E-B4A2] a fact on an axis that left the record is listed apart (left_facts) and never carried
        cid = r[6].split("objects=", 1)[1].split(";")[0].strip()
        out.setdefault((key[1], key[2].split("#")[0]), []).append((r[3], {"*"} if cid == "*" else set(members.get(cid, ())), ax, val))
    return out


def situation_axes(record, op, at, obj=None, tgt=None, details=None):
    """{axis: inside value} for the operation: every situation axis a rule in force names whose operation scope holds the operation, the inside value the class the first such rule names on it. The operation's set and the scope's
    holding are read at the line (the ruling of 13 Nov on membership, M2). AWIG-SW6E PART III: given the act's object `obj`, the value of each PRIOR-ACT axis that the form existence reads (tools/constitution/old_prior_act_readings.py and tools/constitution/key_state_reader.py, once prior_act_reader.py) is the value READ from the act rows
    below the line, not the inside value this function carries; every other axis, and every call without `obj`, is carried inside as before."""
    if record.term_set("operation", op, at) is None:
        return {}
    out, folded = {}, set()
    checks = loop.check_axes(record, op)          # NOTE[SW6E-B5C] a check is the operation's own condition, read by the decider's form (loop.read_checks): no rule names it and no act carries a coordinate for it, so none is routed here
    for rule in record.rules:
        scope = record.scope_at(rule, at)
        if not scope or "operation" not in scope:
            continue
        if not record.class_holds(scope["operation"], op, "operation", at):      # NOTE[RT1-S2] region_query.holds, through the record, at the line
            continue
        for ax, cls in scope.items():
            if ax.startswith(loop.SITUATION) and ax not in out and ax not in folded and ax not in checks:
                if cls in record._succ_classes:          # NOTE[SW6E-PSA-1] a class that follows the succession acts, read as a situation, is answered by the fold's list at the act's line (loop.py chain_stands, PART VIII [S2]): the act carries no coordinate on it
                    folded.add(ax)          # the first rule that names the axis decides, as before: a later rule's class is not carried in its place
                    continue
                out[ax] = cls
    if obj is not None:
        out.update(read_prior_axes(record, op, obj, at, named=out, tgt=tgt, details=details))          # AWIG-SW6E BUILD 5A: the act's target and details reach the readers as the act carries them (NOTE[SW6E-B5C] `out` holds no check now: the call reads the axes it is named, and none is a check's)
    return out


def read_prior_axes(record, op, obj, at, named=None, tgt=None, details=None):
    """AWIG-SW6E PART III THE READER'S ONE CALL FOR ITS TWO CALLERS (the comparison and act_from_map): {axis: 'passes' | 'fails'} for each prior-act axis of the operation that a rule in force names and that the form existence reads, the value told from the
    act rows of the record below the line (key_state_reader.read_axes and old_prior_act_readings.read_axes: the two halves of what prior_act_reader.read_axes gave); no value is carried for it. `named` = the axes a rule in force names (situation_axes), read once by a caller that holds them.
    AWIG-SW6E PART RD-1: `tgt` = the act's target, which a check of the state of a key reads where its key is the operation's target input; a caller that hands none gets no value on those axes.
    AWIG-SW6E BUILD 5A: `details` = the act's details as the act carries them ([(field, detail text)], the form loop.read_details reads); a check keyed on an input other than the object reads that input's value from them, and FAILS where the act carries none (a caller that hands none: the act carries no input)."""
    if named is None:
        named = situation_axes(record, op, at)
    if not named:
        return {}          # NOTE[SW6E-B5C] the checks left the situation: the measure's own call (sw6e_comparison.ask) finds nothing named and carries nothing; the decider's form reads every check
    from . import old_prior_act_readings as old          # AWIG-SW6E PART 6, sitting 1: the one call of the old prior_act_reader.read_axes is its two halves, the two older kinds' (proof side, loaded here and nowhere in the product) then the state of a key's; the axes of the two halves are disjoint (a kind is in the axis name), so the dict is the one the old call gave, in its order
    got = dict((a, v) for a, v in old.read_axes(record, op, obj, at, tgt, details).items() if a in named)
    got.update((a, v) for a, v in ksr.read_axes(record, op, obj, at, tgt, details).items() if a in named)
    got.update((a, v) for a, v in dr.read_axes(record, op, obj, at, tgt, details, only=named).items() if a not in got)          # AWIG-SW6E BUILD 5B-2: the ONE CALL of the evaluator that reads the derivations the record's rows compose (derivation_reader.py): its value for each axis that prior_act_reader gives none; an axis it leaves unread stays unread
    return got


def file_verdict(row):
    """The verdict column's first word (ALLOW or REFUSE); the cell may carry a note after it."""
    return (row["verdict"].split() or [""])[0]


CONSTANT_OBJECTS = {}          # AWIG-SW6E PART LT-C: {operation: the object its definition derives with no input, as the record writes it}, read once (constant_objects)
CONSTANT_TARGETS = {}          # AWIG-SW6E PART LT-C [M1] (2): {operation: the target its definition derives (R14: the object)} for the operations of CONSTANT_OBJECTS whose rule names no target class of its own (constant_targets)


def constant_objects():
    """AWIG-SW6E PART LT-C: {operation: object} for each operation whose definition holds a constant object (the four that the generator names: rules_as_regions.Pack.constant_objects, the one list). THE OBJECT IS THE COMPARISON TOOL'S OWN READING of the
    definition (sw6e_comparison.draft_things over no input): followed here, never written a second time. The comparison tool is loaded on first use (it loads this module back at its own first call)."""
    if not CONSTANT_OBJECTS:
        cmp = importlib.import_module(__package__ + ".sw6e_comparison")
        cmp._load()
        cmp.S.setdefault("defs", cmp.definitions())
        cmp.S.setdefault("classes", {"object": (), "target": ()})          # draft_things refuses a class term; a constant object is a thing, so nothing is read from the side file here
        for op in cmp.rs.Pack().constant_objects():
            obj, target, why = cmp.draft_things(op, {})
            if obj is not None and not why:
                CONSTANT_OBJECTS[op] = obj
                if op in cmp.rs.Pack().constant_target_ops():
                    CONSTANT_TARGETS[op] = target
    return CONSTANT_OBJECTS


def constant_targets():
    """AWIG-SW6E PART LT-C [M1] (2): {operation: target} for the operations of constant_objects whose definition names no target input: the target the comparison tool's draft_things gives (R14), which the generator's rule of the operation names as its target class. HANDOVER keeps the map's target (its rule names the successor's class)."""
    constant_objects()
    return CONSTANT_TARGETS


SCENARIO_INPUTS = []          # AWIG-SW6E PART IN-1: one entry for each act of the second run over a copy: the act's rows with every declared input that the scenario file states (it states none: its cells are the four fields and a free-text note), and the required inputs the act therefore lacks


def laid_act(act, copy):
    """AWIG-SW6E PART IN-1 (design/87 [L1], [L8]): the act of a scenario laid as the comparison tool lays any recorded act: THE COMPARISON TOOL's lay_inputs, CALLED (the one function; this file writes no row and folds no value). A scenario file carries no input (its `details` cell is a note, not a value), so the act row stands alone
    and every required input of the operation is listed as missing, the list that PART IN-2's refusal arm reads. Reads the act, changes nothing of the run: no answer moves."""
    cmp = importlib.import_module(__package__ + ".sw6e_comparison")
    cmp._load()
    if "defs" not in cmp.S:          # read once (setdefault would build the pack's definitions at every call)
        cmp.S["defs"] = cmp.definitions()
    return cmp.lay_inputs(act["operation"], {}, act["actor"], act["object"], act["target"], copy.table, len(copy.lines) + 1, copy=copy)


def inputs_text(entries):
    """INPUTS-LAID.tsv of the second run: one line for each scenario act laid, the totals first"""
    out = ["# the acts of the second run over a copy, laid as the comparison tool lays a recorded act (PART IN-1). A scenario file states no input: each act is its act row alone; the required inputs it lacks are listed for PART IN-2 (no answer moves here).",
           "# acts %d; acts whose operation has a definition that holds params %d; acts lacking a required input %d; read-back failures %d" % (
               len(entries), sum(1 for e in entries if e["declared"]), sum(1 for e in entries if e["missing"]), sum(1 for e in entries if not e["readback"])),
           "file\tstep\toperation\tdeclared inputs\trequired inputs missing\trows\tread-back"]
    out += ["\t".join(str(x) for x in (e["file"], e["step"], e["operation"], len(e["declared"]), ",".join(e["missing"]), e["rows"], "ok" if e["readback"] else "FAILED")) for e in entries]
    return "\n".join(out) + "\n"


def spelled_in(table, name):
    """AWIG-SW6E PART LT-C: the name as the record writes it: the name where the record's table holds it, else the name without its kind prefix (the copy writes a held thing without the prefix unless two things share that spelling: 'root-authority', but 'system:clock'
    where 'clock' is another thing). Nothing is read from a definition here."""
    if name in table.births:
        return name
    for p in line_form.KIND_PREFIXES:
        if name.startswith(p) and name[len(p):] in table.births:
            return name[len(p):]
    return name


def act_from_map(mapping, scn, step, record, first_op, facts=(), constants=None, targets=None):
    """-> (status, act dict or None): the act of the map's row for the scenario's step, its situation axes carried (inside, or the outside value the map states); None for a KEY or an asserted act.
    AWIG-SW6E PART LT-C: `constants` ({operation: object}, constant_objects) gives an act of such an operation the object its definition derives, in place of the thing the map names (the map mirrors the fixture of the kind): no act of the operation can name another."""
    r = mapping.get(("act", scn, step))
    if r is None:
        return "NOT-IN-MAP", None
    status = r[4].split("(")[0]
    if status not in DECIDED_STATUS:
        return status, None
    f, outside = parse_packed(r[3])
    outside = dict((a, v) for a, v in outside.items() if a not in left_axes())          # NOTE[SW6E-B4A2] an outside value on an axis that left the record is listed apart (left_facts) and never carried
    if any(stated_check(a) for a in outside):
        return WAITS_FOR_FORM, None          # NOTE[SW6E-B5C] the map states a check by coordinate (an outside value on a check's axis): the act waits for the form's reading of the operation's own checks, listed apart, never decided on a stated value
    op = first_op if f["op"] == FIRST_OP else f["op"]
    obj = spelled_in(record.table, constants[op]) if constants and op in constants else f["object"]
    tgt = spelled_in(record.table, targets[op]) if targets and op in targets else f["target"]
    act = {"actor": f["actor"], "operation": op, "object": obj, "target": tgt}
    at = record.next_position()
    axes_ = situation_axes(record, op, at)
    read = read_prior_axes(record, op, obj, at, named=axes_, tgt=tgt)          # AWIG-SW6E PART III: a prior-act axis is READ from the act rows of the record, never carried: no inside value, no fact and no outside value of the map is stated for it
    for ax, inside in axes_.items():
        if ax not in read:
            act[ax] = inside
    act.update(read)
    for fop, members, ax, val in facts:                       # a value an earlier carried-out act wrote into the scenario's record (the file's permission value)
        if (fop == op or fop == "*") and (rq.holds(frozenset(members), frozenset((obj,))) or "*" in members) and ax in axes_ and ax not in read:
            act[ax] = val
    for ax, v in outside.items():                             # the map's own statement of an outside value is read last
        if ax in axes_ and ax not in read:
            act[ax] = v
    for ax, v in outside.items():
        act.setdefault(ax, v)
    return status, act


def map_integrity(mapping, record):
    """[(scenario, step, axis, id)]: ids of MAPPED or UNDECLARED acts that are no thing of their axis in the born record (an UNDECLARED operation is expected to be none). Decides nothing."""
    missing = []
    unclassed = unclassed_map(mapping)
    for key, r in sorted(mapping.items()):
        if key[0] != "act" or r[4].split("(")[0] not in DECIDED_STATUS:
            continue
        f, _ = parse_packed(r[3])
        for axis, k in (("actor", "actor"), ("operation", "op"), ("object", "object"), ("target", "target")):
            v = f[k]
            if v == FIRST_OP or v.startswith("UNDECLARED:"):
                continue
            if axis == "actor" and v in unclassed:           # an unclassed actor is born once per inside class and as a counterparty
                for c in (unclassed[v] if unclassed[v] is not None else list(INSIDE_CLASSES) + [COUNTERPARTY]):
                    if not record.is_thing("actor", "%s@%s" % (v, c)):
                        missing.append((key[1], key[2], axis, "%s@%s" % (v, c)))
                continue
            if not record.is_thing(axis, v):
                missing.append((key[1], key[2], axis, v))
    return missing


def store_rows(c1, side, places=False):
    """(c1)'s store rows with the lifecycle words of the loop's record: (c1)'s side text names its rows decide and retire; the record writes approve-rule for a decision and, for an end, a decision row with the detail existence 0 (mtr :9593 (5); NOTE[RT1-S3] ruling 6,
    archi :9775: there is no retirement word). The rename covers the births and the rows alike and is a no-op once (c1)'s own text says approve-rule; the retire birth is the birth of the existence parameter, at the same position."""
    names = {"decide": loop.DECIDE, "retire": loop.RETIRE}
    acts = [t for t in side if t[0] == ACT_KIND]          # [M3] an allowed act's own row: laid after every other row, each name it uses that no row births born first (as the copy's world does)
    side = [t for t in side if t[0] != ACT_KIND]
    out = []
    for r in c1.store_rows(side):
        r = dict(r)
        if r.get("action") in names:
            r["action"] = names[r["action"]]
        if r.get("object") in names and r.get("action") == CREATE:
            r["object"] = names[r["object"]]
        out.append(r)
    for r in out:
        if r.get("action") == loop.RETIRE:          # an end row of (c1)'s text: the decision word with the existence detail, the object piece computed from the rows as they stand
            r["action"], r["object"] = loop.DECIDE, line_form.Detailed(r["object"], loop.end_detail(out))
    decided = set(t[1] for t in side if t[0] == "decide")
    drafts = list(dict.fromkeys(t[1] for t in side if t[0] == "rule" and t[1] not in decided))
    if drafts:                    # NOTE[GL1] mtr :9724 (1): a rule of (c1)'s text that is never decided is a DRAFT; the master record marks it by a draft-rule row, so the loop does not read it as asserted. Laid after the last row: no other position moves
        out.append({"actor": CREATOR, "action": CREATE, "object": loop.DRAFT})
        out += [{"actor": CREATOR, "action": loop.DRAFT, "object": r} for r in drafts]
    if places:          # AWIG-SW6E PART SP-1: the births' place links lie after the last row of the side file's world and before the act rows, so no act row moves from the end
        out += birth_places(c1, side, out)
    if acts:
        rows = [act_row(t) for t in acts]
        born = set(r["object"] for r in out if r.get("action") == CREATE and isinstance(r.get("object"), str))
        new = []
        for r in rows:
            for _col, n in line_form.row_names(r):
                if n not in born and n not in new:
                    new.append(n)
        out += [{"actor": CREATOR, "action": CREATE, "object": n} for n in new] + rows
    return out


def act_row(t):
    """AWIG-SW6E PART III [M3]: the store row of an act tuple (act, actor, operation, object, target, 0): the act's own actor, its operation's word, its object and its target as the act names them; no target when the act names none"""
    _k, actor, op, obj, tgt = t[:5]
    row = {"actor": actor, "action": op, "object": obj}
    if tgt not in (None, "", "-"):
        row["target"] = tgt
    return row


def birth_places(c1, side, rows):
    """AWIG-SW6E PART SP-1: the place links of the scratch world's births, as the one writer's bare write lays them (tools/constitution/one_writer.py place_link): ONE nesting link into the record's root for each THING and each RULE the side births (never a class, a region or the root itself); a thing whose place the side file states (a nesting-link row names it) keeps that place. -> [row dict]; none where the world holds no root."""
    root = loop.root_birth([r["object"] for r in rows if r.get("action") == CREATE and isinstance(r.get("object"), str)])
    if root is None:
        return []
    classes = set(t[1] for t in side if t[0] == "class")
    placed = set(t[2] for t in side if t[0] == "link" and t[1] == c1.NESTING_LINK)
    out = []
    for name in dict.fromkeys(t[1] for t in side if t[0] in ("thing", "rule")):
        if name == root or name in classes or name in placed:
            continue
        out.append({"actor": CREATOR, "action": c1.CREATE_REL, "object": name, "target": line_form.Detailed(root, c1.NS_DETAIL)})
    return out


def build_record(c1, side):
    table, lines = rs.encode(store_rows(c1, side, places=True))
    return loop.Record(lines, table)


# ---------------------------------------------------------------------------------------------------------------------------------- the copy (mtr :9710)

# AWIG-SW6E PART 6, sitting 1: read_copy and copy_table MOVED, unchanged, to tools/constitution/copy_reader.py (the product's own reader of a copy: the product's one entry (the ask over a copy) loads it, and the product loads no proof tool); this tool keeps both names for its callers.
from .copy_reader import read_copy, copy_table  # noqa: E402,F401


END_DETAIL = "%s-0" % loop.EXISTENCE          # NOTE[RT1-S3] the name-form detail of an end row: extra_rows writes it, Copy.record turns the parameter's name into its id


def extra_rows(tuples, maker):
    """[dict] the store rows of the scenario world's side tuples (the births of its things, classes and rules, a rule written or retired), in the written form of tools/regions/rules_as_regions.py store_rows (the same kinds, the same
    rows); a kind it does not write is refused. The detail of a region, holds or scope row is the axis NAME here; Copy.record turns it into the id the master record writes."""
    rows = []
    for kind, a, b_, c, d, _ in tuples:
        if kind in ("thing", "class"):
            region = rs.region_name(b_, a)
            rows.append({"actor": maker, "action": line_form.Detailed(rs.REGION, b_), "object": region, "target": a})
            rows.append({"actor": maker, "action": line_form.Detailed(rs.HOLDS, b_), "object": a, "target": region})
        elif kind == "member":
            rows.append({"actor": maker, "action": line_form.Detailed(rs.HOLDS, b_), "object": c, "target": rs.region_name(b_, a)})
        elif kind == "link":
            rows.append({"actor": maker, "action": a, "object": b_, "target": c})
        elif kind == "scope":
            rows.append({"actor": maker, "action": line_form.Detailed(loop.SCOPE, b_), "object": a, "target": c})
        elif kind in ("outcome", "cite"):
            rows.append({"actor": maker, "action": kind, "object": a, "target": c})
        elif kind == "decide":
            rows.append({"actor": maker, "action": loop.DECIDE, "object": a, "target": a})
        elif kind == "load":          # NOTE[SV1P1] the mirror of the sample program's load row: the maker's row, act INCARNATION-LOAD, the crafted actor its object
            rows.append({"actor": maker, "action": loop.rq.RUN_LOAD, "object": a})
        elif kind == "shed":          # NOTE[SV1P2A] the shed row of a program: the maker's row, the shed's word, the program its object
            rows.append({"actor": maker, "action": loop.rq.RUN_SHED, "object": a})
        elif kind == "retire":          # NOTE[RT1-S3] ruling 6: the end is a decision row with the detail existence 0; Copy.record writes the id of the existence parameter into the detail
            rows.append({"actor": maker, "action": loop.DECIDE, "object": line_form.Detailed(a, END_DETAIL), "target": a})
        elif kind == ACT_KIND:          # [M3] an allowed act's own row: by its own actor, not the maker
            rows.append(act_row((kind, a, b_, c, d, 0)))
            if isinstance(_, str) and _:          # [SW6E-LR-2] the class that an actor-making act states rides on its row to the lay
                rows[-1][ACT_CLASS] = _
        elif kind != "rule":
            raise ValueError("a scenario tuple of the kind %r has no row in the copy's world" % kind)
    return rows


def founded_by_row(record, rows, new):
    """NOTE[SW6E-PIV] {name: index of its row} for the names of `new` that a FOUNDING row of `rows` itself births (archi :11805 (1), :11830 (1), (3)): a row whose action is an operation that the record's own definition rows mark as founding (loop.Record.founding), whose object is a name no earlier row of the batch uses
    in any column and that no row of the record has born. Such a name is born by that row, never by a scaffold row before it; every other new name is born as before.
    [SW6E-LR-2, THE ONE RULE of plan list ADDENDUM 10b item 3] A row whose action is the word of an operation-making or actor-making act (loop.BIRTH_LINES, the decider's own list) founds its object the same way: CREATE-OP's row founds its operation, the row of CREATE-ACCOUNT and of CREATE-ACTOR its actor. A mints_from row on a name already born is no birth: its name is not in `new`."""
    out, seen = {}, set()
    for i, r in enumerate(rows):
        o = r.get("object")
        if isinstance(r.get("action"), str) and (record.is_founding_word(r["action"]) or record.in_words(loop.BIRTH_LINES, r["action"])) and isinstance(o, str) and o in new and o not in seen and o not in out:
            out[o] = i
        seen.update(n for _, n in line_form.row_names(r))
    return out


def class_links(maker, rows):
    """[SW6E-LR-2] -> ([the rows with the class key taken off], [the link rows]) the ONE kind link of each actor that an actor-making act brings into being, into the class that the act states: CREATE-RELATIONSHIP, the actor, the class with the kind word (the copy's own form of a thing's class link). The link rows are laid AFTER the act rows, so no line of a row moves."""
    out, links = [], []
    for r in rows:
        cls = r.get(ACT_CLASS)
        out.append(dict((k, v) for k, v in r.items() if k != ACT_CLASS))
        if cls is not None and isinstance(r.get("object"), str):
            links.append({"actor": maker, "action": "CREATE-RELATIONSHIP", "object": r["object"], "target": line_form.Detailed(cls, KIND_WORD)})
    return out, links


def spelled_action(table, word):
    """[M3] the spelling of an act word in the copy's table: the word itself, or, where the copy holds the same text as another thing too (key-bind is a thing and op:key-bind an operation) so that the bare word is ambiguous, the operation's own birth with its kind prefix.
    The spelling is read from the table, never guessed; a word the table cannot place is returned as it is and the form refuses it by name."""
    try:
        table.resolve("action", word)
        return word
    except line_form.LineFormRefused as e:
        if e.name != line_form.AMBIGUOUS_NAME:
            return word
    for p in line_form.KIND_PREFIXES:
        if p + word in table.births:
            try:
                table.resolve("action", p + word)
                return p + word
            except line_form.LineFormRefused:
                continue
    return word


class Copy(object):
    """A candidate copy read as the record: its lines and names table, the Record over its rows (loop.Record, the axis written as an id), and the scenario world laid after its last row."""

    def __init__(self, d):
        self.dir = d
        self.lines, names = read_copy(d)
        self.table = copy_table(names, self.lines)
        self.maker = line_form.decode_line(self.lines[0], self.table)[0]["actor"]      # the actor of the copy's first row: the maker of the rows the scenario world adds
        self.base = loop.Record(self.lines, self.table, axis_ids=True)

    def index(self):
        """[side tuple] the thing and member rows of the copy's regions, in the shape birth_rows reads (_index): each term with a region on an axis, and each member another than itself that the region holds."""
        out = []
        for rec in self.base.store.regions.values():
            ax = self.base.axis_name(rec["axis"])
            out.append(("thing", rec["term"], ax, "-", "-", 0))
            members = rec["members"]
            told = self.base.computed_by(rec["term"], ax, None)
            if told is not None and told[0] == "world":          # AWIG-SW6E BUILD 4A-3 (b), item (3): a class told by a world lists no member row; its members are THE EVALUATOR's (the things whose recorded chain reaches the world)
                members = [x for x in self.base.things(ax) if told[1] in self.base.chain(x, ax, (), None)]
            kset = self.base.kind_members(rec["term"], ax, None) if told is None else None
            if kset is not None:          # AWIG-SW6E PART KD-1: a kind set lists no member row of a thing that carries its kind link; its members are THE EVALUATOR's (what it lists and the things whose chain reaches one)
                members = list(members) + sorted(kset - frozenset(members))
            out += [("member", rec["term"], ax, m, "-", 0) for m in dict.fromkeys(members) if m != rec["term"]]
        return out

    def placements(self, tuples):
        """AWIG-SW6E BUILD 4A-3 (b): a thing that the scenario's world births as a MEMBER of a class told by a world (a mirror of the copy's thing: the map's own things) lies in that world: ONE nesting link row into it, as the old law has every record in a space. The copy's classes told by a world list no member row, so what such a class holds
        is what its chain reaches; without the link the scenario's thing would lie in no place and be held by no class of a world. A thing already placed by a tuple of the scenario is not linked again."""
        out, seen = [], set()
        for kind, a, b_, c, _d, _n in tuples:
            if kind != "member":
                continue
            told = self.base.computed_by(a, b_, None)
            if told is None or told[0] != "world" or (c, told[1]) in seen or c == told[1]:
                continue
            seen.add((c, told[1]))
            out.append({"actor": self.maker, "action": "CREATE-RELATIONSHIP", "object": c, "target": line_form.Detailed(told[1], "NS")})
        return out

    def record(self, tuples):
        """The Record over the copy's rows and, after its last row, the rows of the scenario's side tuples: the names they use that the table does not hold are born first, one row each (placed at the next positions)."""
        rows, links = class_links(self.maker, extra_rows(tuples, self.maker))          # [SW6E-LR-2] the class links of the actors that the acts bring into being, laid after all the rows
        own_rows_n = len(rows)
        rows = rows + links + self.placements(tuples)
        new = []
        for r in rows:
            wanted = [n for _, n in line_form.row_names(r)]
            if isinstance(r["action"], line_form.Detailed):
                wanted.append(r["action"].extra)           # the axis the detail names is born before the id of it is written
            if isinstance(r["object"], line_form.Detailed) and r["object"].extra == END_DETAIL:
                wanted.append(loop.EXISTENCE)              # NOTE[RT1-S3] an end row names the existence parameter in its detail: born first if the copy holds none
            for n in wanted:
                if n not in self.table.births and n not in new:
                    new.append(n)
        first = len(self.lines) + 1
        own = founded_by_row(self.base, rows[:own_rows_n], new)          # NOTE[SW6E-PIV] a name that a founding row births is that row's own birth: no scaffold row for it
        new = [n for n in new if n not in own]
        ids = dict((n, first + k) for k, n in enumerate(new))
        ids.update((n, first + len(new) + i) for n, i in own.items())
        table2 = self.table.supplemented(ids)
        act0 = next(n for n in ("CREATE-INFO", "CREATE-OP", CREATE) if n in table2.births)
        out = list(self.lines) + [line_form.encode_row({"actor": self.maker, "action": act0, "object": n}, table2, [TIME, TIME, TIME]) for n in new]
        out += [laid_line(table2, r) for r in rows]
        return loop.Record(out, table2, axis_ids=True)

    def lay(self, record, tuples, kind_links=(), places=None):
        """[PART III-B; AWIG-SW6E PART D-1] the record of a world with the allowed acts' own rows laid at ITS END (the record only grows: design/86 F1), or None when the world must be built again. The rows are the act rows of `tuples` and no other kind (a rule written or a thing born by the scenario is built from its tuples, as before); each name they use that the table does not
        hold is born first, one row each, as `record` does; the lines grow and nothing before them moves. The rows are laid by the ONE method of the Record that takes rows at its end (loop.Record.grown: every row kind, a detailed object and target among them; the record laid after is left as it was); [SW6E-LR-2, ADDENDUM 10c] `kind_links` = [(name, kind class)]: the kind link of each name that a scaffold row bears (the live reading's advance lays what its ask bore; the kinds are read by the caller from the operation's definition, sw6e_comparison.kind_links_of); `places` = {object: place}: the one detail that the measure's own lay_place gives a founding row's object.
        None when that method REFUSES by name (a name the Record
        reads from its table is born by the rows, the classes that follow the succession acts change, a region is born twice): the world is then built from its tuples."""
        if not tuples or any(t[0] != ACT_KIND for t in tuples) or not isinstance(record, loop.Record):
            return None
        rows, links = class_links(self.maker, extra_rows(tuples, self.maker))          # [SW6E-LR-2] the class links of the actors that the acts bring into being, laid after all the rows
        own_rows_n = len(rows)
        rows = rows + links
        table, new = record.table, []
        for r in rows:
            for _col, n in line_form.row_names(r):
                if n not in table.births and n not in new:
                    new.append(n)
        first = len(record.lines) + 1
        own = founded_by_row(record, rows[:own_rows_n], new)          # NOTE[SW6E-PIV] a name that a founding row births is that row's own birth: no scaffold row for it
        new = [n for n in new if n not in own]
        kinds = [(n, k) for n, k in kind_links if n in new]
        ids = dict((n, first + k) for k, n in enumerate(new))
        ids.update((n, first + len(new) + len(kinds) + i) for n, i in own.items())
        table2 = table.supplemented(ids)
        act0 = next(n for n in ("CREATE-INFO", "CREATE-OP", CREATE) if n in table2.births)
        out = [line_form.encode_row({"actor": self.maker, "action": act0, "object": n}, table2, [TIME, TIME, TIME]) for n in new]
        out += [laid_line(table2, {"actor": self.maker, "action": "CREATE-RELATIONSHIP", "object": n, "target": line_form.Detailed(k, KIND_WORD)}) for n, k in kinds]
        if places:
            from . import sw6e_comparison as _cmp          # the measure's own lay_place: the one function that lays a place
            rows = [_cmp.lay_place(table2, dict(r, **{_cmp.PLACE_KEY: places[r["object"]]}), note=False) if isinstance(r.get("object"), str) and r["object"] in places and r.get("action") != "CREATE-RELATIONSHIP" else r for r in rows]
        out += [laid_line(table2, r) for r in rows]
        try:
            return record.grown(out, table2, laid=True)          # NOTE[SW6E-PIV] [SW6E-PV-G] the founding reading of the rows laid and laid_from, in the one method
        except loop.GrowRefused:
            return None


def laid_line(table2, r):
    """AWIG-SW6E PART D-1: the line of one row of a scenario world, in the ONE form, for the world built from its tuples (Copy.record) and the world grown by rows (Copy.lay): the axis a detail names written as its id, the spelling of an act word the copy holds, the end detail's parameter as its id"""
    if isinstance(r["action"], line_form.Detailed):
        r = dict(r, action=line_form.Detailed(r["action"].value, table2.id_of(r["action"].extra)))
    elif isinstance(r["action"], str):
        r = dict(r, action=spelled_action(table2, r["action"]))
    if isinstance(r["object"], line_form.Detailed) and r["object"].extra == END_DETAIL:
        r = dict(r, object=line_form.Detailed(r["object"].value, "%s-0" % table2.id_of(loop.EXISTENCE)))
    return line_form.encode_row(r, table2, [TIME, TIME, TIME])


def run_mapped(side_text, mapping, acts, first_op, c1=None, copy=None):
    """-> (results, listed_apart, base record). side_text: (c1)'s side file; mapping: overlay(...) of the maps; acts: [(scenario row, act dict)] of the scenario files, in file order.
    THE REPLAY: the scenario's world starts as (c1)'s regions with the map's things, classes and genesis rules born; every ALLOWED act is carried out and recorded in that scenario's own record before the next step is decided: ITS OWN ROW (its actor, its operation's word, its object and its target as the act names them; AWIG-SW6E PART III [M2], [M3])
    and, where its step has effect rows (a rule written, a rule retired), those rows; so a scenario's own GRANT, rule and revoke acts, and each prior act a later act reads on a situation axis, are in force for its next steps. A refused act lays no row. No scenario sees another's."""
    if copy is None:
        c1 = c1 or load_c1()
        side0 = c1.parse_side(side_text)
        side = side0 + birth_rows(side0, mapping, first_op)
        build = lambda tuples: build_record(c1, tuples)
    else:                                      # NOTE[GL1] --copy: the regions in force are the rows of the copy; the side file is not read, and only the scenario world's own tuples are laid after the copy's last row
        side = birth_rows(copy.index(), mapping, first_op)
        build = copy.record
    base_record = build(side)
    effects = effects_index(mapping, first_op)
    facts = facts_index(mapping)
    unclassed = unclassed_map(mapping)
    scn_side, scn_record, scn_facts, started, stale = {}, {}, {}, set(), {}
    lay = copy.lay if copy is not None else (lambda record, tuples: None)          # [PART III-B] the copy's world takes the acts' own rows at its end; the side file's world is built from its tuples
    results, apart = [], []
    constants, targets = (constant_objects(), constant_targets()) if copy is not None else (None, None)          # AWIG-SW6E PART LT-C: over a copy the object of an act of such an operation is its definition's constant; the side file's own run keeps the map's thing
    for row, _cells in acts:
        scn = scenario_of(row)
        if scn not in started:                 # step 0: what the scenario's world holds from its genesis (a rule written, a value written; the body's stored mode left with SV1 part 2A, so its fact is inert map data)
            started.add(scn)
            scn_facts[scn] = list(facts.get(("*", "0"), [])) + list(facts.get((scn, "0"), []))      # every genesis first, then the scenario's own
            if (scn, "0") in effects:
                scn_side[scn] = side + effects[(scn, "0")]
                scn_record[scn] = build(scn_side[scn])
        if scn in stale:                       # rows were laid after this scenario's record was made: they are laid at the end of the world the scenario has (the act rows), else it is built from its tuples (once for any number of rows)
            pending = stale.pop(scn)
            scn_record[scn] = lay(scn_record.get(scn, base_record), pending) or build(scn_side[scn])
        record = scn_record.get(scn, base_record)
        status, act = act_from_map(mapping, scn, row["step"], record, first_op, scn_facts.get(scn, ()), constants, targets)
        if act is not None and copy is not None:          # AWIG-SW6E PART IN-1: the act's rows laid beside the ask; the ask below is the same ask
            li = laid_act(act, copy)
            SCENARIO_INPUTS.append({"file": row["file"], "step": row["step"], "operation": act["operation"], "declared": li["declared"], "missing": li["missing"], "rows": len(li["rows"]), "readback": li["readback"]["ok"]})
        base = {"file": row["file"], "lifecycle": row["lifecycle"], "step": row["step"], "scenario": scn, "actor": row["actor"], "operation": row["operation"], "object": row["object"],
                "target": row["target"], "file_verdict": file_verdict(row), "file_cited": row["cited"], "status": r_status(mapping, scn, row), "act": act}
        extra_reason = (mapping.get(("reason", scn, row["step"])) or [None] * 7)[3]
        if act is None:
            why = mapping.get(("act", scn, row["step"]), ["", "", "", "", "", "", "no row"])[3]
            base.update({"verdict": "-", "cite": "-", "by": "-", "same": None, "reason": "%s: not decided (%s)%s" % (status, why, " | " + extra_reason if extra_reason else "")})
            apart.append(base)
            continue
        must_not = is_must_not(row)
        if act["actor"] in unclassed:
            labels = unclassed[act["actor"]] if unclassed[act["actor"]] is not None else list(INSIDE_CLASSES) + ([COUNTERPARTY] if must_not else [])
            runs = [(c, dict(act, actor="%s@%s" % (act["actor"], c))) for c in labels]
        else:
            runs = [("-", act)]
        variants = []
        for label, a_ in runs:
            v = loop.decide(a_, record)
            variants.append((label, v["verdict"], v["cite"], v["by"], explain(v)))
        vs = [x[1] for x in variants]
        fv = base["file_verdict"]
        same = True if all(v == fv for v in vs) else (False if all(v != fv for v in vs) else "MIXED")      # MIXED: the verdict changes with the actor's class
        summary = vs[0] if len(set(vs)) == 1 else "BY-CLASS"
        first = variants[0]
        if len(set(vs)) > 1:
            reason = "the verdict changes with the actor's class: " + "; ".join("%s=%s" % (x[0], x[1]) for x in variants)
        else:
            reason = first[4]
        if status == CHECKER:
            reason = "the loop reads %s by region (%s); the row checker refuses it at the write by L25 (the file states the pair): listed as the checker's refusal, not a difference" % (summary, first[2])
        if extra_reason:
            reason += " | " + extra_reason
        base.update({"verdict": summary, "cite": first[2] if len(variants) == 1 else ("by class" if len(set(vs)) > 1 else first[2]), "by": first[3] if len(variants) == 1 else "membership", "same": same,
                     "reason": reason, "variants": variants, "must_not": must_not})
        (results if status == MAPPED else apart).append(base)
        if summary == "ALLOW" and (scn, row["step"]) in facts:        # the carried-out act wrote a value that the scenario's next acts read
            scn_facts[scn] = list(scn_facts.get(scn, ())) + facts[(scn, row["step"])]
        laid = own_rows(summary, runs) + (effects.get((scn, row["step"]), []) if summary == "ALLOW" else [])          # the act is carried out and recorded (design/79 section 5): what it writes is in force for this scenario's next steps. AWIG-SW6E PART III [M2], [M3]: the record holds the ALLOWED act's OWN ROW, by each actor that was allowed (a refused act lays none), and the rows it writes, as the maker's rows
        if laid:
            scn_side[scn] = scn_side.get(scn, side) + laid
            stale[scn] = stale.get(scn, []) + laid
    return results, apart, base_record


def own_rows(verdict, runs):
    """AWIG-SW6E PART III [M2], [M3]: the side tuples of the act's OWN rows for the scenario's world: one for each actor that was allowed, by that actor, when the verdict is ALLOW; none for a refused act (a refused act is not carried out: design/79 section 5)"""
    if verdict != "ALLOW":
        return []
    return [(ACT_KIND, a_["actor"], a_["operation"], a_["object"], a_["target"], 0) for _label, a_ in runs]


def is_must_not(row):
    """A must-not act: a row of the must-not file or a row of lifecycle M (the owner's must-not situations)."""
    return row["file"] == os.path.basename(MUST_NOT) or row["lifecycle"] == "M"


def explain(v):
    near = []
    for rule, ans in v["read"]:
        held_n = [a for a, ok in ans.items() if ok]
        if len(held_n) >= 3 and not all(ans.values()):
            near.append((len(held_n), rule, [a for a, ok in ans.items() if not ok]))
    near.sort(key=lambda t: (-t[0], t[1]))
    if v["by"] == "form":
        return "form: %s on the axis %s: %s" % (v["cite"][5:], v["axes"][0], v["detail"][:120])
    if v["verdict"] == "ALLOW":
        return "allowed under %s" % v["cite"]
    return "no rule in force holds the point; nearest: %s" % ("; ".join("%s (out on %s)" % (r, ",".join(o)) for _, r, o in near[:3]) or "none holds three axes")


def r_status(mapping, scn, row):
    r = mapping.get(("act", scn, row["step"]))
    return r[4] if r else "NOT-IN-MAP"


def load_c1():
    from . import rules_as_regions as c1
    c1.rq, c1.rs, c1.line_form = loop.rq, loop.rs, loop.line_form          # NOTE[GL1] one instance of the store's modules for the rows' classes (two loads make two Detailed classes); the tool's file is not edited
    return c1


def c1_for_tests():
    """(c1)'s tool loaded for the loop's instances; the tests build made-up worlds with it."""
    return load_c1()


def run_files(copy_dir=None):
    """The one command's work: (c1)'s side file + both maps + the three scenario files; with a copy folder the regions are the rows of the copy and the side file is not opened."""
    side_text, copy = "", None
    if copy_dir is None:
        with open(SIDE, encoding="utf-8") as fh:
            side_text = fh.read()
    else:
        copy = Copy(copy_dir)
    texts = []
    for p in map_paths():
        with open(p, encoding="utf-8") as fh:
            texts.append(fh.read())
    acts, _bad = read_acts()
    return run_mapped(side_text, overlay(*texts), acts, first_declared_operation(), copy=copy)


def stop_d(results):
    """-> (decided, differing, quarter exceeded): over the MAPPED acts only."""
    n = len(results)
    diff = sum(1 for r in results if r["same"] is not True)          # an act whose verdicts differ from the file's in every class, or change with the class, is not equal
    return n, diff, n > 0 and diff * 4 > n


HEAD = "file\tlifecycle\tstep\tactor\toperation\tobject\ttarget\tfile_verdict\tloop_verdict\tloop_cite\tby\tsame\tstatus\tby_class\treason"


def by_class(r):
    v = r.get("variants") or []
    return "; ".join("%s=%s" % (x[0], x[1]) for x in v if x[0] != "-") or "-"


def _line(r):
    same = "-" if r["same"] is None else ("yes" if r["same"] is True else ("CLASS-DEPENDENT" if r["same"] == "MIXED" else "NO"))
    return "\t".join([r["file"], r["lifecycle"], r["step"], r["actor"], r["operation"], r["object"], r["target"], r["file_verdict"], r["verdict"], r["cite"], r["by"], same, r["status"], by_class(r), r["reason"]])


def counts(results):
    n = len(results)
    eq = sum(1 for r in results if r["same"] is True)
    dep = sum(1 for r in results if r["same"] == "MIXED")
    return n, eq, n - eq - dep, dep


def second_text(results, apart, copy_dir=None):
    n, diff, over = stop_d(results)
    _n, eq, differ, dep = counts(results)
    lines = (["# THE REGIONS IN FORCE WERE READ FROM THE ROWS OF THE COPY %s (candidate-founding.lines, candidate-names.tsv), NOT FROM THE SIDE FILE" % copy_dir] if copy_dir else []) + ["# AWIG-GL1 SECOND RUN OVER MAPS 1 TO 4: every MAPPED act of the three scenario files decided over build (c1)'s regions with the mapped things born; an act whose actor states no distinction is decided once per inside class (and once as a counterparty in a must-not act); the file's verdict beside the loop's",
             "# decided acts first (these alone count for stop (d)); the acts listed apart (KEY, ASSERTED, UNDECLARED) follow, each with why",
             HEAD] + [_line(r) for r in results]
    lines.append("# %d DECIDED acts: %d equal, %d differ in every class, %d change with the actor's class (listed for the file's author); %d not equal (%s); stop (d) %s" %
                 (n, eq, differ, dep, diff, "%.0f percent" % (100.0 * diff / n) if n else "-", "FIRES: more than a quarter are not equal" if over else "does not fire"))
    lines.append("# LISTED APART, not decided and not counted: " + ", ".join("%s %d" % (k, sum(1 for r in apart if r["status"].split("(")[0] == k)) for k in (KEYED, ASSERTED, UNDECLARED, CHECKER)))
    lines += [_line(r) for r in apart]
    return "\n".join(lines) + "\n"


def differences_text(results):
    lines = ["file\tlifecycle\tstep\tactor\toperation\tobject\ttarget\tfile_verdict\tfile_cited\tkind\tloop_verdict\tby_class\treason"]
    for r in results:
        if r["same"] is not True:
            lines.append("\t".join([r["file"], r["lifecycle"], r["step"], r["actor"], r["operation"], r["object"], r["target"], r["file_verdict"], r["file_cited"],
                                    "class-dependent: the file's author states the actor" if r["same"] == "MIXED" else "differs", r["verdict"], by_class(r), r["reason"]]))
    return "\n".join(lines) + "\n"


def per_class_text(results):
    """One line per (act, class): the per-class verdict listing, beside the file's."""
    lines = ["file\tlifecycle\tstep\tactor_cell\toperation\tclass\tfile_verdict\tloop_verdict\tcite\tequal\treason"]
    for r in results:
        for label, verdict, cite, by, why in r.get("variants") or []:
            if label == "-":
                continue
            lines.append("\t".join([r["file"], r["lifecycle"], r["step"], r["actor"], r["operation"], label, r["file_verdict"], verdict, cite, "yes" if verdict == r["file_verdict"] else "NO", why]))
    return "\n".join(lines) + "\n"


def apart_text(apart):
    lines = ["file\tlifecycle\tstep\tstatus\tactor\toperation\tobject\ttarget\twhy"]
    for r in apart:
        lines.append("\t".join([r["file"], r["lifecycle"], r["step"], r["status"], r["actor"], r["operation"], r["object"], r["target"], r["reason"]]))
    return "\n".join(lines) + "\n"


def main(argv):
    if "--scratch" in argv:
        text = decisions_text()
        if "--write" in argv:
            with open(argv[argv.index("--write") + 1], "w", encoding="utf-8") as fh:
                fh.write(text)
        sys.stdout.write(text)
        return 0 if text.rstrip().endswith("0 differ") else 1
    if "--second" in argv:
        # NOTE[GL1] the one command: writes SECOND-RUN.txt, DIFFERENCES.tsv and LISTED-APART.tsv; it never writes a map file (the maps are frozen)
        copy_dir = argv[argv.index("--copy") + 1] if "--copy" in argv else None
        results, apart, _record = run_files(copy_dir)
        text, diff, ap, pc = second_text(results, apart, copy_dir), differences_text(results), apart_text(apart), per_class_text(results)
        if "--write" in argv:
            d = argv[argv.index("--write") + 1]
            for name, body in (("SECOND-RUN.txt", text), ("DIFFERENCES.tsv", diff), ("LISTED-APART.tsv", ap), ("PER-CLASS.tsv", pc)) + ((("INPUTS-LAID.tsv", inputs_text(SCENARIO_INPUTS)),) if SCENARIO_INPUTS else ()):
                with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                    fh.write(body)
        sys.stdout.write([ln for ln in text.split("\n") if ln.startswith("# ") and "DECIDED" in ln][0] + "\n")
        return 0
    if "--files" in argv:
        acts, bad = read_acts()
        print("%d acts read, %d rows that cannot be read as acts" % (len(acts), len(bad)))
        for row, why in bad:
            print("  " + why)
        return 0
    sys.stderr.write(__doc__)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
