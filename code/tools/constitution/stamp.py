#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library host tool that, for a proposed act over a scratch record, finds the views whose region holds the
# act's point, climbs the declared nesting from the view the act was made through to every parent, runs the existing per-row checks module over the rows each view's own region holds, and stamps the act with the view's identity,
# the hash of its rule list at the act's line and that line; it reads carried stamps against the required ones and hands the decision loop a read of them; it decides nothing, shows no row and writes no row of a record).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""stamp.py - THE STAMPER (AWIG-CC8 re-cut 1 and re-cut 2; design/79 v0.35 section 9 'the view loop'; T-B-028, T-B-029; C09, C16, L4, L5, L10, L15; the owner's words of 7 Nov, board :9600 to :9606).

    python3 tools/stamper/stamp.py --scratch [--write DIR]    the climb, the early answers, the required stamps and lifecycle 10 steps 7 to 10 over the scratch world (STAMPS.txt when a directory is given)
    python3 tools/stamper/stamp.py --depth [--write DIR]      RE-CUT 2: the climb at the floor, at a depth of one step and at the ceiling, side by side; the record mark; lifecycle 10 at the floor and the ceiling (STAMPS-DEPTH.txt, DUTY-KEY.tsv)
    python3 tools/stamper/stamp.py --check                    the checks A2 (i) to (vi) of re-cut 1 and R2-A2 (i) to (vi) of re-cut 2, printed
    python3 tools/stamper/stamp.py --plants                   the plants of both re-cuts, each made on a copy and each red; the unplanted control green

RE-CUT 2 (board :9604 to :9606, plan AWIG-CC8-THE-STAMPER-RE-CUT-2): THE CLIMB GOES TO THE DEPTH THE BODY'S STAMP-DEPTH DUTY ROW NAMES. The duty row is a rule of the law (an obligation, design/79 5.0) whose actor class holds the body, decided by the owner,
read at the act's line position like every rule (L3, L10). Its outcome is a class on the situation axis `sit.stamp-depth` whose members are STEPS up the declared nesting: the depth is the count of those steps, never a list of view ids (a class
that holds a view id is refused by name). NO duty row in force: depth 0, the terminal view alone (L4, the default is no: the owner's floor, written nowhere). The widest duty row in force wins (the owner's rows widen above the floor). The ceiling is
a depth that reaches the master view. In addition every view a HOLDING rule's required stamps name (T-B-029) and that lies on the act's declared climb is stamped at any depth. THE RECORD MARK: each stamp is marked kept where the floor (a rule's
decision and retirement rows, the link rows that place a thing in a class a rule in force names) or a record-level duty row (outcome class on `sit.record-level`, whose members are kinds of act) names the act's kind, else not kept; the stamper writes
no row. The dials move detection and completeness and never a verdict (design/53 L11).

THE THREE PARTS, KEPT APART (plan list v3, Addendum 3 item 3): the VIEW is a filter list over the record (tools/views/reader.py declares it as rows); the READER shows its rows (run here only to know which rows a view holds);
THE STAMPER is this module: the compliance gate at the view. For a proposed act it
  1. finds the RELEVANT views, the view regions that hold the act's point (the reader's own box test: computed, never declared);
  2. starts at the TERMINAL view (named on the act's own row) and climbs its DECLARED NESTING (`vnests` rows: child view, parent view; several parents lawful, every parent climbed). A declared parent that does not
     hold the act's point is refused by name; a nesting that returns to a view it left is refused by name;
  3. in each climbed view runs THE ONE CHECKS MODULE (tools/foundation/row_check.py, run and not copied) over the rows that view's region holds, with the act as the next row, and reads the act's cells. A check the
     module refuses that the whole record passes reads `not checked here` (the rows it needs lie outside the view); check 7 reads `not checked here` always (the line position is the writer's alone, L10); check 5's
     region half is the decision loop (tools/gate_loop/loop.py, run and not copied) over the view's own rule list;
  4. STAMPS the act: the view's id, the hash of its rule list at the act's line, the line. A VIEW'S ANSWER (its checks, its region half) IS RETURNED AND NEVER THE DECISION: the decision is the loop's over every rule in force.
THE REQUIRED STAMPS: a stamped-class rule names one situation axis `sit.stamps.<rule>` whose class is a class of views (C16). The stamper reads FOR EVERY listed view (C09) the stamp the act carries: missing, from a later line,
or a hash that differs from the view's rule list at the act's line is refused BY NAME; the loop is handed the class itself as the coordinate when every stamp is present and current and `stamps-lacking` otherwise, and the
rule's own region decides. A stale stamp on an act no rule requires stamps for is a finding and never a veto (T-B-028); a stamp adds detection and never legitimacy (design/53 L11).
A VIEW'S RULE LIST at line p: the rules in force at p whose scope region lies INSIDE the view's region (every axis the view's box names: the rule names a class there, held by or equal to the box's class); the terminal view is
the smallest, so it reads the fewest rules. Its hash: sha256 over the sorted lines `rule TAB scope TAB since=<first line of the rule's segment in force>`.

THE WORLD is the reader's scratch record (tools/views/reader.py: V-WORKFORCE, V-EXECUTIVES, V-OS and the rest) with the rows this module adds before and after the reader's own events: `vnests` rows, the rules' scope rows,
the operations' declaration rows and the rules' approval rows (events that only V-OS's region holds), a rule R4 decided then retired, a stamped-class rule RS, and the class of views RS names. Nothing is written to a record.
"""
import sys

sys.dont_write_bytecode = True

import ast
import copy
import hashlib
import importlib.util
import os
import re
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import reader as RD                 # run only
from . import loop as GL                  # run only
from . import row_check as RC        # run only: THE one checks module
from . import scenarios as SC         # run only: reads the lifecycle scenario file and GL1's evidence folder
line_form, rq, rs = RD.line_form, RD.rq, RD.rs

VNESTS = "vnests"
STAMPS_AXIS = "sit.stamps."
LACKING = "stamps-lacking"
ACT_TIME = "2026-11-06T09:00:00+00:00"
CHECKS = RC.CHECKS
SHORT = {"yes": "yes", "no": "NO", "nch": "not-here", "na": "-"}
BASE_LINKS = (("V-EXECUTIVES", "V-WORKFORCE"),)

# the names of the refusals the stamper makes
NO_TERMINAL, TERMINAL_NOT_HOLDING, PARENT_NOT_HOLDING, NESTING_CYCLE = "no-terminal-view", "terminal-view-does-not-hold-the-point", "declared-parent-does-not-hold-the-point", "nesting-cycle"
STAMP_MISSING, STAMP_STALE, STAMP_LATER, STAMP_TWICE = "stamp-missing", "stamp-stale", "stamp-from-a-later-line", "stamp-twice"
DEPTH_AS_VIEWS, DEPTH_NOT_STEPS, STAMP_BEYOND = "depth-read-as-a-list-of-view-ids", "depth-names-no-step", "stamp-beyond-the-depth"          # RE-CUT 2

# RE-CUT 2: the body's two duty rows (obligations whose actor class holds the body, decided by the owner) and the words they use
DEPTH_AXIS, RECORD_AXIS = "sit.stamp-depth", "sit.record-level"       # NOTE[CC8] the outcome of a duty row is a class on a situation axis, stored as the scratch set stores T-B-029's stamps axis (a scope row); WHAT for mtr (DUTY-KEY.tsv)
OWNER, BODY_CLASS, ALL_ACTS = "owner", "the-body", "all-acts"
STAMP_OP, RECORD_OP, PLACE = "stamp-climb", "record-act", "place"
STEPS = ("step-1", "step-2", "step-3")                                 # the dots of the depth dimension: a step up the declared nesting; a depth is a count of them
DEPTH_ONE, DEPTH_TOP, RECORDED_READS = "depth-one-step", "depth-to-master", "recorded-reads"
DUTY_DEPTH_1, DUTY_RECORD_1, DUTY_CEIL = "DUTY-STAMP-DEPTH-1", "DUTY-RECORD-LEVEL-1", "DUTY-STAMP-DEPTH-CEILING"
DUTY_RULES = (DUTY_DEPTH_1, DUTY_RECORD_1, DUTY_CEIL)
DUTY_NAMES = (OWNER, BODY_CLASS, ALL_ACTS, STAMP_OP, RECORD_OP, PLACE) + STEPS + (DEPTH_ONE, DEPTH_TOP, RECORDED_READS) + DUTY_RULES
STEP_NAME = re.compile(r"^step-(\d+)$")          # NOTE[RL-1D] a step of the depth dimension as a record names it: step-<n>; step-0 is the floor (the immediate view: the owner's minimum), never counted; the dimension is read, not listed
LEVEL_FLOOR = "LEVEL.floor"                      # NOTE[RL-1D] the copy's class of the record level's floor (its members are the kinds of act the floor keeps); read only where a world is told to (floor_class)
COPY_BODY = "SYSTEM"                             # NOTE[RL-1D] the body as the shell's copy names it: the one running entity whose duties the duty rows are (the actor of its floor duty rows); the scratch set names it RD.OS_VIEWER
FLOOR_STEPS, CEILING_STEPS = 0, len(STEPS)                              # the floor: the terminal view alone; the ceiling: every step the dimension holds, so every parent to the master view
FLOOR_KINDS = (GL.DECIDE, GL.RETIRE)                                   # the record level's floor: a rule's decision and retirement rows (and the link rows that place a thing in a class a rule in force names: PLACE)


class StampRefused(ValueError):
    """A refusal by name: .name is one of the names above; .reason says which view and why."""

    def __init__(self, name, reason):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason


# ---------------------------------------------------------------------------------------------------------------------------------- the scratch world

SCOPES = {      # rule -> {axis: class or thing}: GL1's scratch scopes (R1 to R3), a rule R4 decided then retired, and the stamped-class rule RS
    "R1": {"actor": "workforce", "operation": "read", "object": "policy-document", "target": "policy-document"},
    "R2": {"actor": "executives", "operation": "edit", "object": "policy-document", "target": "policy-document"},
    "R3": {"actor": "interns", "operation": "read", "object": "handbook", "target": "handbook"},
    "R4": {"actor": "executives", "operation": "read", "object": "handbook", "target": "handbook"},
    "RS": {"actor": "executives", "operation": "publish", "object": "handbook", "target": "handbook", STAMPS_AXIS + "RS": "RS-views"},
}
NEW_NAMES = [VNESTS, "CREATE-OP", "approve-rule", GL.RETIRE, "R4", "RS", "RS-views", LACKING]          # NOTE[RT1-S3] ruling 6: the retirement word is gone; the name born at its place is the existence parameter (GL.RETIRE, the label of the end), so no later line position moves
DECLARED_OPS = ("read", "edit", "publish")


def _leaf(axis, t):
    C, D = RD.CREATOR, line_form.Detailed
    return [{"actor": C, "action": D(rs.REGION, axis), "object": rs.region_name(axis, t), "target": t},
            {"actor": C, "action": D(rs.HOLDS, axis), "object": t, "target": rs.region_name(axis, t)}]


# NOTE[CC8] RE-CUT 2: the scratch world writes a rule's life ONCE, as approve-rule rows (mtr :9593 (5)); NOTE[RT1-S3] the end of a rule is a decision row with the detail existence 0 (ruling 6, archi :9775); the reader's own decide and retire events of a rule are written in my copy of the rows so
def _extra_rows(links):
    """The rows added before the reader's events (declarations: births, regions, scopes, nesting, the operations' declaration rows and the rules' approval rows)."""
    C, D = RD.CREATOR, line_form.Detailed
    rows = [{"actor": C, "action": RD.CREATE, "object": n} for n in NEW_NAMES]
    for op in ("CREATE-OP", "approve-rule", GL.RETIRE):      # NOTE[CC8] the module's three recognised acts are operations of the all-operations class, so only V-OS's region holds their rows (the other views lack them: 'not checked here')
        rows += _leaf("operation", op)
        rows.append({"actor": C, "action": D(rs.HOLDS, "operation"), "object": op, "target": rs.region_name("operation", "all-operations")})
    ax = STAMPS_AXIS + "RS"
    rows.append({"actor": C, "action": D(rs.REGION, ax), "object": rs.region_name(ax, "RS-views"), "target": "RS-views"})
    rows += [{"actor": C, "action": D(rs.HOLDS, ax), "object": m, "target": rs.region_name(ax, "RS-views")} for m in ("RS-views", "V-EXECUTIVES", "V-WORKFORCE")]
    rows += _leaf(ax, LACKING)
    for rule, scope in SCOPES.items():
        rows += [{"actor": C, "action": D(GL.SCOPE, a), "object": rule, "target": scope[a]} for a in sorted(scope)]
    rows += [{"actor": C, "action": D(VNESTS, "view"), "object": child, "target": parent} for child, parent in links]
    os_ = RD.OS_VIEWER
    rows += [{"actor": os_, "action": "CREATE-OP", "object": op, "target": op} for op in DECLARED_OPS]
    return rows


def _trailing_rows():
    """[(row, time)] after the reader's events: R4 decided, RS decided, then R4 ended (approve-rule rows only; the end is the one form, with the detail existence 0)."""
    os_ = RD.OS_VIEWER
    seq = [(GL.DECIDE, "R4"), (GL.DECIDE, "RS"), (GL.RETIRE, "R4")]      # NOTE[CC8] ONE word for a decision row (mtr :9593 (5)); NOTE[RT1-S3] an end is that word with the detail existence 0 (ruling 6), written by _life
    return [(_life(os_, a, r), "2026-11-06T08:00:%02d+00:00" % i) for i, (a, r) in enumerate(seq)]


END_MARK = "end"          # NOTE[RT1-S3] ruling 6: the detail of an end row while the rows are names; _resolve_ends writes the id text of the existence parameter (loop.end_detail) once the rows are assembled


def _life(actor, a, rule):
    """A decision row, or for a = GL.RETIRE the end of the rule: the decision row whose object piece carries the detail existence 0 (the one form, archi :9775)."""
    if a == GL.RETIRE:
        return {"actor": actor, "action": GL.DECIDE, "object": line_form.Detailed(rule, END_MARK), "target": rule}
    return {"actor": actor, "action": a, "object": rule, "target": rule}


def _resolve_ends(rows):
    """The rows with every end row's detail written as the id text of the existence parameter, read from where the assembled rows birth it."""
    return [dict(r, object=line_form.Detailed(r["object"].value, GL.end_detail(rows))) if isinstance(r.get("object"), line_form.Detailed) and r["object"].extra == END_MARK else r for r in rows]


class World(object):
    """The scratch record read three ways over ONE set of lines: the reader's record (views), the loop's record (rules), and the pieces of each line (for the checks module)."""

    def __init__(self, lines, table, blobs=None, axis_ids=False, body=None, floor_class=None):
        self.lines, self.table = list(lines), table
        self.body, self.floor_class = (RD.OS_VIEWER if body is None else body), floor_class          # NOTE[RL-1D] the body's name and the floor class of the record level: the scratch set's (the defaults) or the copy's (world_of_the_copy)
        self.rd = RD.Record(self.lines, table, blobs=blobs)          # NOTE[RL-1D] blobs: the copy's content store; with none given a blob reference of the copy stops this read at blob-missing (reader.blob_text, by name)
        self.gl = GL.Record(self.lines, table, axis_ids=axis_ids)
        self.names = dict((line_form.id_text(p), n) for p, n in table.names.items())
        self.pieces = []
        for ln in self.lines:
            head, tab, slot = ln.rstrip("\n").partition("\t")
            self.pieces.append((head.split(" "), slot if tab else None))
        self.event_pos = set(e["pos"] for e in self.rd.events)
        self._held, self._lists, self._cells = {}, {}, {}
        self.views = [v for v in self.rd.view_order if self.rd.raw[v]["kind"] in RD.FILTER_KINDS]
        self.decl = dict((v, self.rd.declaration(v)) for v in self.views)
        self.links = {}
        for ln in self.lines:
            row, _, _ = line_form.decode_line(ln, table)
            act = row["action"]
            if isinstance(act, line_form.Detailed) and act.value == VNESTS:
                self.links.setdefault(row["object"], []).append(row["target"])
        kids, named = {}, set()
        for c, ps in self.links.items():
            for p in ps:
                kids.setdefault(p, []).append(c)
                named.update((c, p))
        self.below = dict((t, rs.chain_reach([t], lambda x: kids.get(x, ()), down=True)) for t in named)      # NOTE[SW6E-SB-1] the declared view nesting read by the ONE walk (region_store.chain_reach, downward): {view: the views below it, itself included}

    def next_position(self):
        return len(self.lines) + 1

    def position_of(self, action, obj):
        """The line position of the first row whose action is the plain name and whose object is the thing. NOTE[RT1-S3] a rule's decision and its end are life rows of the loop's record (an end is the decision row with the detail existence 0): read from its life, by kind."""
        for pos, kind in self.gl.life.get(obj, ()):
            if kind == action and action in (GL.DECIDE, GL.RETIRE):
                return pos
        for pos, ln in enumerate(self.lines, 1):
            row, _, _ = line_form.decode_line(ln, self.table)
            if row["action"] == action and row["object"] == obj:
                return pos
        raise KeyError((action, obj))


def _class(axis, cls, members):
    """A class on an axis as the reader writes one: its region, and a holds row for the class itself (so it is never empty) and for each member."""
    C, D = RD.CREATOR, line_form.Detailed
    region = rs.region_name(axis, cls)
    return [{"actor": C, "action": D(rs.REGION, axis), "object": region, "target": cls}] + [{"actor": C, "action": D(rs.HOLDS, axis), "object": m, "target": region} for m in [cls] + list(members)]


# NOTE[CC8] the duty operations (stamp-climb, record-act) are not members of all-operations, so no scratch view's rule list holds a duty row and re-cut 1's hashes stand; the alternative (they are members) moves V-OS's hash at the duty rows' lines
DUTY_SCOPES = {      # NOTE[CC8] RE-CUT 2: each duty row is an obligation of the body (C16): the scope names the body class, its operation, the acts it is done on, and the outcome class on a situation axis
    DUTY_DEPTH_1: {DEPTH_AXIS: DEPTH_ONE},
    DUTY_RECORD_1: {RECORD_AXIS: RECORDED_READS},
    DUTY_CEIL: {DEPTH_AXIS: DEPTH_TOP},
}
DUTY_OPS = {DUTY_DEPTH_1: STAMP_OP, DUTY_RECORD_1: RECORD_OP, DUTY_CEIL: STAMP_OP}


def _duty_rows(variant):
    """[(row, time)] after the trailing rows: the body's duty rows, each decided by the owner. In line order: the declarations (no duty row in force: THE FLOOR), the stamp-depth row of one step decided, the record-level row naming
    the ordinary kind `read` decided, the one-step row retired (THE FLOOR AGAIN, the owner setting it back down), the stamp-depth row at the ceiling decided (THE CEILING, the end of the record). variant 'ladder': the good rows;
    'as-views': a plant, the one-step class holding a view id where it should hold a step; 'both': the one-step row is never retired, so two depth rows stand together; 'other-actor': the duty rows name the workforce, not the body."""
    C, D = RD.CREATOR, line_form.Detailed
    rows = [{"actor": C, "action": RD.CREATE, "object": n} for n in DUTY_NAMES]
    rows += _leaf("actor", OWNER) + _class("actor", BODY_CLASS, [RD.OS_VIEWER])
    for op in (STAMP_OP, RECORD_OP, PLACE):
        rows += _leaf("operation", op)
    rows.append({"actor": C, "action": D(rs.HOLDS, "operation"), "object": PLACE, "target": rs.region_name("operation", "all-operations")})       # the one new operation a gate act is made with: V-OS holds it like the other operations
    rows += _class("object", ALL_ACTS, []) + _class("target", ALL_ACTS, [])
    for st_ in STEPS:
        rows += _leaf(DEPTH_AXIS, st_)
    one = ["V-WORKFORCE"] if variant == "as-views" else [STEPS[0]]
    rows += _class(DEPTH_AXIS, DEPTH_ONE, one) + _class(DEPTH_AXIS, DEPTH_TOP, STEPS)
    rows += _leaf(RECORD_AXIS, "read") + _class(RECORD_AXIS, RECORDED_READS, ["read"])
    for rule in DUTY_RULES:
        scope = {"actor": "workforce" if variant == "other-actor" else BODY_CLASS, "operation": DUTY_OPS[rule], "object": ALL_ACTS, "target": ALL_ACTS}
        scope.update(DUTY_SCOPES[rule])
        rows += [{"actor": C, "action": D(GL.SCOPE, a), "object": rule, "target": scope[a]} for a in sorted(scope)]
    seq = [(GL.DECIDE, DUTY_DEPTH_1), (GL.DECIDE, DUTY_RECORD_1), (GL.RETIRE, DUTY_DEPTH_1), (GL.DECIDE, DUTY_CEIL)]
    if variant == "both":          # the one-step row is never retired: two stamp-depth rows stand at the end (the widest is read)
        seq = [(GL.DECIDE, DUTY_DEPTH_1), (GL.DECIDE, DUTY_RECORD_1), (GL.DECIDE, DUTY_CEIL)]
    rows += [_life(OWNER, a, r) for a, r in seq]
    return [(r, "2026-11-06T08:%02d:%02d+00:00" % (10 + i // 60, i % 60)) for i, r in enumerate(rows)]


def duty_marks(world):
    """{name: the line position an act stands at}: 'floor' (no duty row in force), 'depth-1' (the one-step row), 'depth-1-and-record' (the one-step row and the record-level row), 'floor-again' (the one-step row retired), 'ceiling' (the end).
    {} for a world with no duty rows."""
    d1, rec, top = (world.gl.life.get(r) for r in DUTY_RULES)
    if not (d1 and rec and top) or len(d1) < 2:
        return {}
    return {"floor": d1[0][0], "depth-1": d1[0][0] + 1, "depth-1-and-record": rec[0][0] + 1, "floor-again": d1[1][0] + 1, "ceiling": top[0][0] + 1}


_WORLDS = {}          # a world is read and never changed, so one is built once per nesting in a process


def scratch_world(links=BASE_LINKS, duty="ladder"):
    """The scratch world. duty: 'ladder' (the default: re-cut 1's world and the body's duty rows after it), None (re-cut 1's world alone: no duty row anywhere, so the floor throughout), 'as-views' (a plant), 'both' (two depth rows in force) or 'other-actor' (the duty rows name the workforce)."""
    key = (tuple(links), duty)
    if key not in _WORLDS:
        _WORLDS[key] = _build_world(links, duty)
    return _WORLDS[key]


def _build_world(links, duty):
    rows, times = RD.scratch_rows(extra=_extra_rows(links))
    n_events = len(times)
    n_head = len(rows) - n_events
    for i in range(n_head, len(rows)):          # NOTE[CC8] the reader's rule events decide and retire are written as approve-rule rows, an end with the detail existence 0 (a copy of the rows; the reader is run, not edited)
        r = rows[i]
        if r["action"] in ("decide", "retire") and r["object"] in RD.RULES:
            rows[i] = dict(r, action=GL.DECIDE) if r["action"] == "decide" else dict(r, action=GL.DECIDE, object=line_form.Detailed(r["object"], END_MARK))          # NOTE[RT1-S3] an end is the decision row with the detail existence 0
    tail = _trailing_rows() + (_duty_rows(duty) if duty else [])
    rows = _resolve_ends(rows + [r for r, _ in tail])
    stamps = [RD.TIME] * n_head + list(times) + [t for _, t in tail]
    table = line_form.names_to_ids(rows)
    table.require_all_born()
    lines = [line_form.encode_row(r, table, [t, t, t]) for r, t in zip(rows, stamps)]
    return World(lines, table)


def world_of_the_copy(folder):
    """NOTE[RL-1D] The stamper's world over the shell's kept copy in `folder` (read only): its lines and names as the checker reads them, its content store given to the reader, its situation axes written as ids, the body named as the copy names it and the record level's floor class named. The duty rows the stamper reads are then the copy's own."""
    lines, names = SC.read_copy(folder)
    return World(lines, SC.copy_table(names, lines), blobs=os.path.join(folder, "blobs"), axis_ids=True, body=COPY_BODY, floor_class=LEVEL_FLOOR)


# ---------------------------------------------------------------------------------------------------------------------------------- the act

def make_act(actor, operation, obj, target=None, view=None, at=None, cite=None):
    return {"actor": actor, "operation": operation, "object": obj, "target": obj if target is None else target, "view": view, "at": at, "cite": cite}


def act_point(act):
    return dict((a, act[a]) for a in GL.ACT_AXES)


def act_line(world, act):
    """The proposed act as the row it would stand as (never written): the actor, the operation, the object, the target, the rule cited."""
    row = {"actor": act["actor"], "action": act["operation"], "object": act["object"], "target": act["target"]}
    if act.get("cite"):
        row["rule_cited"] = act["cite"]
    return line_form.encode_row(row, world.table, [ACT_TIME] * 3)


def act_line_position(world, act):
    return act["at"] if act.get("at") is not None else world.next_position()


# ---------------------------------------------------------------------------------------------------------------------------------- relevance and the climb

# NOTE[CC8] the stamps owed are read from the declared nesting a second way, so a climb that drops a parent cannot hide its own gap (PLANT 1)
def declared_above(world, view):
    """Every view above the given one in the declared nesting, found by growing a set until it stops growing (a second route to the climb: the stamps owed are read from this, the climb is checked against it)."""
    above = set(t for t, below in world.below.items() if view in below)      # NOTE[RT1-S1] re-tied to region_query.scan_below (AGREE2.tsv): a view is above `view` when `view` lies below it
    if not any(p in world.below.get(view, ()) for p in world.links.get(view, ())):
        above.discard(view)      # the view is its own ancestor only when the nesting returns to it (a cycle)
    return above


def holds_point(world, view, act):
    """The view's region holds the act's point: the reader's own box test over the act as an event (computed, never declared)."""
    ev = dict(act_point(act), cite=act.get("cite"), t=RD.epoch(ACT_TIME))
    decl = world.decl[view]
    return any(RD.box_holds(world.rd, decl, b, ev) for b in decl.box_ids)


def relevant_views(world, act):
    return [v for v in world.views if holds_point(world, v, act)]


def climb(world, act):
    """-> [view]: the terminal view first, then every parent of the declared nesting in turn (several parents lawful, every parent climbed, each once). Refused by name when the act names no view or an undeclared one,
    when a view on the climb does not hold the act's point, and when the nesting returns to a view it left."""
    terminal = act.get("view")
    if not terminal or terminal not in world.decl:
        raise StampRefused(NO_TERMINAL, "the act names no declared terminal view: %r" % (terminal,))
    if not holds_point(world, terminal, act):
        raise StampRefused(TERMINAL_NOT_HOLDING, "%s does not hold the act's point" % terminal)
    order, queue = [terminal], [terminal]
    while queue:
        v = queue.pop(0)
        for p in world.links.get(v, ()):  # PLANT-1-SITE
            if p == terminal or (p in order and _reaches(world, p, v)):
                raise StampRefused(NESTING_CYCLE, "%s is nested in %s, which is nested in %s" % (v, p, v))
            if p in order:
                continue
            if p not in world.decl or not holds_point(world, p, act):
                raise StampRefused(PARENT_NOT_HOLDING, "%s declares %s as a parent and %s does not hold the act's point" % (v, p, p))
            order.append(p)
            queue.append(p)
    return order


def _reaches(world, a, b):
    """The declared nesting leads from a up to b."""
    return a == b or a in world.below.get(b, ())      # NOTE[RT1-S1] re-tied to region_query.scan_below (AGREE2.tsv): a leads up to b when a lies below b


# ---------------------------------------------------------------------------------------------------------------------------------- RE-CUT 2: the body's duty rows, the depth, the record mark

# NOTE[CC8] a duty row is found by the situation axis its outcome names and by its actor class holding the body; a rule of another actor class is passed over; several rows in force: the widest wins (the owner's rows widen above the floor, archi :9604 (2), :9605)
def duty_rules(world, at, axis):
    """[(rule, scope)]: the rules in force at the line position that name the situation axis and whose actor class holds the body (a duty of the body, read by the body as its behaviour; a rule of another actor class is not its duty)."""
    out = []
    for rule in dict.fromkeys(world.gl.rules):          # NOTE[RL-1D] each rule once: a founded rule that is later ended stands twice in the loop's list (a decided rule and an asserted one)
        scope = world.gl.scope_at(rule, at)  # PLANT-RL1D-3-SITE
        if scope is None or axis not in scope:
            continue
        if scope.get("actor") is None or not world.gl.member(scope["actor"], world.body, "actor", at=at):          # the body's membership read at the line (the ruling of 13 Nov, M1)
            continue
        out.append((rule, scope))
    return out


def outcome_members(world, axis, cls, at=None):
    """The members of a duty row's outcome class, the class itself left out. NOTE[RL-1D] with a line position: the members the record lists BELOW the line (the loop's own reading at the line, L3, L10), so a member listed after the act's line is not read."""
    if at is not None:
        got = world.gl.term_set(axis, cls, at)
        if got is None:
            raise StampRefused(DEPTH_NOT_STEPS, "the outcome class %s has no region on %s at line %d" % (cls, axis, at))
        return sorted(m for m in got if m != cls)
    a = world.gl.store.ask_term(cls, axis)
    if not a["found"]:
        raise StampRefused(DEPTH_NOT_STEPS, "the outcome class %s has no region on %s" % (cls, axis))
    return [m for m in a["members"] if m != cls]


def step_number(name):
    """-> n for a name of the form step-<n> (a step of the depth dimension), else None. NOTE[RL-1D] step-0 is the floor: a thing of the dimension that is no step up the nesting and no refusal."""
    m = STEP_NAME.match(name) if isinstance(name, str) else None
    return int(m.group(1)) if m else None


# NOTE[CC8] the depth is a COUNT of the step things the outcome class holds; no word of the frozen paper gives a unit for it, so DUTY-KEY.tsv carries the form for mtr's word; a class that holds a view id is refused by name (archi :9604 (3))
def stamp_depth(world, at):
    """-> (steps, [(rule, steps)]): the depth of the climb at the line position, a COUNT OF STEPS up the declared nesting, relative to the terminal view. The widest stamp-depth duty row in force wins (the owner's rows widen above the floor). NO duty row
    in force: 0, the terminal view alone (L4, the default is no). A class that holds a view id is refused by name: the depth is never a list of view ids (archi :9604 (3))."""
    used = []
    for rule, scope in duty_rules(world, at, DEPTH_AXIS):
        members = outcome_members(world, DEPTH_AXIS, scope[DEPTH_AXIS], at)
        views = [m for m in members if m in world.decl]
        if views:
            raise StampRefused(DEPTH_AS_VIEWS, "the duty row %s names the view ids %s where a depth is a count of steps" % (rule, ", ".join(views)))
        odd = [m for m in members if step_number(m) is None]  # PLANT-RL1D-2-SITE
        if odd:
            raise StampRefused(DEPTH_NOT_STEPS, "the duty row %s names %s, which is no step of the depth dimension" % (rule, ", ".join(odd)))
        used.append((rule, len(set(m for m in members if step_number(m)))))          # NOTE[RL-1D] step-0 is the floor: listed beside the steps (the copy's classes list it), never counted
    if not used:
        return FLOOR_STEPS, []  # PLANT-R2-1-SITE
    return max(n for _, n in used), used


def floor_kinds(world, at):
    """The kinds of act the record level's floor keeps: the scratch set's two (FLOOR_KINDS), or, for a world told its floor class, the members that class lists below the line (the copy's own rows; none when the class lists none there)."""
    if world.floor_class is None:
        return FLOOR_KINDS
    got = world.gl.term_set(RECORD_AXIS, world.floor_class, at)
    return tuple(sorted(m for m in got if m != world.floor_class)) if got else ()


def record_kinds(world, at):
    """-> (kinds, [rule]): the kinds of act the record-level duty rows in force at the line position name (their outcome classes on the record-level axis); none in force: no kind beyond the floor."""
    kinds, used = set(), []
    for rule, scope in duty_rules(world, at, RECORD_AXIS):
        kinds |= set(outcome_members(world, RECORD_AXIS, scope[RECORD_AXIS], at))  # PLANT-RL1D-1-SITE
        used.append(rule)
    return kinds, used


def class_named_by_a_rule(world, cls, at):
    """A rule in force at the line position names the class on some axis of its scope (not a rule that is a duty of the body)."""
    return any(cls in scope.values() for rule in world.gl.rules for scope in [world.gl.scope_at(rule, at)] if scope is not None and DEPTH_AXIS not in scope and RECORD_AXIS not in scope)          # NOTE[RL-1D] a duty row is a rule that names a duty axis, in the scratch set and in the copy


# NOTE[CC8] the kind of an act is its operation; the link row of the floor is the operation `place` with the class as its target; the mark never reads the verdict (a refusal is a row too, L18); WHAT for mtr (DUTY-KEY.tsv)
def record_mark(world, act, at):
    """-> (kept, why). THE RECORD MARK: a stamp is kept only on an act the record level names (L18): the floor (a rule's decision and retirement rows, the link rows that place a thing in a class a rule in force names on an axis) or a
    record-level duty row in force at the line. An act the level does not name is read by the gate and leaves no row, so its stamps are not kept. The stamper writes no row; this only marks. The verdict plays no part."""
    kind = act["operation"]
    if kind in floor_kinds(world, at):
        return True, "the floor: a rule's decision or retirement row (%s)" % kind
    if kind == PLACE and class_named_by_a_rule(world, act["target"], at):
        return True, "the floor: a link row placing a thing in %s, a class a rule in force names on an axis" % act["target"]
    kinds, used = record_kinds(world, at)
    if kind in kinds:
        return True, "the record-level duty row %s names the kind %s" % (", ".join(used), kind)
    return False, "no row of the floor and no record-level duty row names the kind %s: the gate reads the act and leaves no row" % kind


def steps_from(world, terminal, order):
    """{view: the fewest steps up the declared nesting from the terminal view}, over the views of the climb."""
    dist, queue = {terminal: 0}, [terminal]
    while queue:
        v = queue.pop(0)
        for p in world.links.get(v, ()):
            if p in order and p not in dist:
                dist[p] = dist[v] + 1
                queue.append(p)
    return dist


def holding_stamp_rules(world, act, at):
    """[rule]: the rules in force at the line that name a stamps axis and whose region holds the act's point on the four axes (a HOLDING rule, T-B-029)."""
    out = []
    for rule in world.gl.rules:
        scope = world.gl.scope_at(rule, at)
        if scope is not None and requires_stamps(scope) and all(scope.get(a) is not None and world.gl.member(scope[a], act[a], a, at=at) for a in GL.ACT_AXES):          # each member read at the line (the ruling of 13 Nov, M1)
            out.append(rule)
    return out


def stamp_naming_views(world, act, at):
    """T-B-029: the views the required stamps of a HOLDING rule name: each is stamped at any depth where it lies on the climb."""
    out = set()
    for rule in holding_stamp_rules(world, act, at):
        scope = world.gl.scope_at(rule, at)
        for axis in requires_stamps(scope):
            out |= set(m for m in world.gl.store.ask_term(scope[axis], axis)["members"] if m in world.decl)
    return out


# NOTE[CC8] the declared climb is read whole and refused by name where the nesting is broken, at any depth; only the views within the depth, and those a holding rule's required stamps name, are stamped
def stamped_views(world, act, at, steps):
    """-> [view] in climb order: the terminal view, every parent within `steps` steps, and every view a holding rule's required stamps name that lies on the climb. The climb is read whole (and refused by name where the declared nesting is broken)."""
    order = climb(world, act)
    dist = steps_from(world, act["view"], order)
    named = stamp_naming_views(world, act, at)
    return [v for v in order if dist[v] <= steps or v in named]


def owed_plain(world, act, at, steps):
    """The views the act owes a stamp, found a second way: levels grown from the terminal view one step at a time, plus the views a holding rule's required stamps name found by a plain scan of the lifecycle rows, kept to the declared climb."""
    view = act["view"]
    got, frontier = {view}, {view}
    for _ in range(steps):
        frontier = set(p for v in frontier for p in world.links.get(v, ())) - got
        got |= frontier
    named = set()
    for rule in world.gl.rules:
        rows = world.gl.life[rule]
        active = None
        for i, (pos, kind) in enumerate(rows):
            if kind == GL.DECIDE and pos + 1 <= at:
                nxt = rows[i + 1][0] if i + 1 < len(rows) else None
                if nxt is None or at <= nxt:
                    active = pos
        if active is None:
            continue
        scope = dict(world.gl.versions[rule])[active]
        axes = [a for a in scope if a.startswith(STAMPS_AXIS)]
        if axes and all(scope.get(a) is not None and act[a] in world.rd.scan.get((a, scope[a]), ()) for a in GL.ACT_AXES):
            for a in axes:
                named |= set(m for m in world.rd.scan.get((a, scope[a]), ()) if m in world.decl)
    return got | (named & ({view} | declared_above(world, view)))


def plain_steps(world, at):
    """The depth found a second way: the lifecycle rows read straight, the outcome class's members read from the lines (the reader's member sets), the widest of the stamp-depth rows of the body's class in force at the line."""
    best = 0
    for rule in dict.fromkeys(world.gl.rules):
        rows = world.gl.life.get(rule)
        if rows is None:          # NOTE[RL-1D] an asserted rule (a founded one: the copy's floor duty rows): no decision row, in force by its own rows: the loop's one reading of its scope
            scope = world.gl.scope_at(rule, at)
            if scope is None:
                continue
            cls = scope.get(DEPTH_AXIS)
            if cls is not None and world.body in world.rd.scan.get(("actor", scope.get("actor")), ()):
                best = max(best, len([m for m in set(world.rd.scan.get((DEPTH_AXIS, cls), ())) - {cls} if step_number(m)]))
            continue
        active = None
        for i, (pos, kind) in enumerate(rows):
            if kind == GL.DECIDE and pos + 1 <= at:
                nxt = rows[i + 1][0] if i + 1 < len(rows) else None
                if nxt is None or at <= nxt:
                    active = pos
        if active is None:
            continue
        scope = dict(world.gl.versions[rule])[active]
        cls = scope.get(DEPTH_AXIS)
        if cls is not None and world.body in world.rd.scan.get(("actor", scope.get("actor")), ()):
            best = max(best, len([m for m in set(world.rd.scan.get((DEPTH_AXIS, cls), ())) - {cls} if step_number(m)]))          # NOTE[RL-1D] step-0 is the floor, never counted
    return best


# ---------------------------------------------------------------------------------------------------------------------------------- a view's rule list and its hash

def segment_at(world, rule, at):
    for seg, scope in world.gl.spans(rule):
        if rq.holds((seg["start"], seg["stop"]), at):      # NOTE[RT1-S1] the rule version's segment (an open end None is a ray) holds the line position: region_query.holds, word 9 (AGREE2.tsv)
            return seg, scope
    return None, None


# NOTE[CC8] a view's rule list = the rules in force whose region lies INSIDE the view's region (other readings, 'meets', make a view's no impossible: a rule that holds the point always meets a view that holds it); WHAT for mtr
def rule_list(world, view, at):
    """[(rule, scope, since)] in rule order: the rules in force at the line whose scope region lies inside the view's region (a box with a time segment holds no rule: a rule's region has no time axis)."""
    if (view, at) in world._lists:
        return world._lists[(view, at)]
    decl = world.decl[view]
    out = []
    for rule in world.gl.rules:
        seg, scope = segment_at(world, rule, at)
        if seg is None:
            continue
        if any(b not in decl.segments and RD.in_region(world.rd, decl.boxes[b], dict((a, scope.get(a)) for a in decl.boxes[b])) for b in decl.box_ids):   # NOTE[RT1-S1] the rule's class on each axis the box names is a member of the box's class, asked of words.region through the reader's in_region (the retired local inside is gone)
            out.append((rule, scope, seg["start"]))
    world._lists[(view, at)] = out
    return out


# NOTE[CC8] the hash scheme is mine (sha256 over sorted 'rule, scope, since' lines); no scheme for a rule list exists in the frozen words; WHAT for mtr
def list_hash(entries):
    lines = sorted("%s\t%s\tsince=%d" % (rule, ";".join("%s=%s" % (a, scope[a]) for a in sorted(scope)), since) for rule, scope, since in entries)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------------------------------------------------------------- a view's own rows and the one checks module

def held_events(world, view):
    """The event rows the view's region holds (the reader's own selection), in line order; read once per view."""
    if view not in world._held:
        world._held[view] = RD.select(world.rd, world.decl[view])
    return world._held[view]


def view_positions(world, view, at):
    """The line positions (from 1) of the view's own rows before the act's line: every row that is no event (the births, the regions and the declarations), and the events the view's region holds."""
    held = held_events(world, view)
    return [p for p in range(1, min(at, world.next_position())) if p not in world.event_pos or p in set(e["pos"] for e in held)]


def candidate_of(world, positions, act):
    """A candidate for the checks module: the rows at the positions, in order, and the proposed act as the next row. -> (candidate, the act's row number)."""
    rows = []
    for n, p in enumerate(positions, 1):
        pieces, slot = world.pieces[p - 1]
        rows.append(RC.Row(n, pieces, slot))
    head, tab, slot = act_line(world, act).rstrip("\n").partition("\t")
    rows.append(RC.Row(len(rows) + 1, head.split(" "), slot if tab else None))
    cand = RC.Candidate(rows, world.names, [])
    cand.raw = [world.lines[p - 1] for p in positions] + [act_line(world, act)]
    return cand, len(rows)


def module_cells(world, positions, act):
    """-> {check: (state, why)} for the act's row: the ONE checks module over the rows at the positions (run, never copied)."""
    key = (tuple(positions), tuple(sorted(act_point(act).items())), act.get("cite"))
    if key not in world._cells:
        cand, n = candidate_of(world, positions, act)
        rep = RC.run_checks(cand)
        world._cells[key] = dict((c, (rep.cells[n][c], rep.why.get((n, c), ""))) for c in CHECKS)
    return world._cells[key]


def whole_positions(world, at):
    return list(range(1, min(at, world.next_position())))


# NOTE[CC8] the module cannot tell a missing row from a refusal; the whole-record run can: S refused and F passes means the view lacks rows, read 'not checked here'
def read_cell(check, here, whole):
    """The cell of one check as the view states it. A refusal or a gap on the view's rows that the whole record does not share reads 'not checked here'; a refusal both share is the view's NO."""
    state, why = here
    if state == RC.NA:
        return ("na", why)
    if state == RC.PASS:
        return ("yes", why)
    if state == RC.NOTCHK:
        return ("nch", why)
    if whole[0] == RC.PASS:
        return ("nch", "rows outside the view: the whole record passes; the view's own rows say: " + why)
    return ("no", why)


def requires_stamps(scope):
    return [a for a in scope if a.startswith(STAMPS_AXIS)]


# NOTE[CC8] check 5's region half is the loop over a copy of its record with the view's own rule list; a rule that requires stamps is read as if every stamp were present and answers 'not here'
def region_half(world, entries, act, at):
    """Check 5, region half, read by the decision loop over a copy of its record whose rule list is the view's own. A rule that requires stamps cannot be answered until the stamps are made: it is read as if every stamp
    were present, and a view that would hold the point only through such a rule answers `not here` (pending the stamps), never yes and never no."""
    readable = [r for r, scope, _ in entries if not requires_stamps(scope)]
    waiting = [(r, scope) for r, scope, _ in entries if requires_stamps(scope)]
    vrec = copy.copy(world.gl)
    vrec.rules = readable
    v = GL.decide(dict(act_point(act), at=at), vrec)
    if v["verdict"] == GL.ALLOW:
        return ("yes", "the view's list holds the point under %s" % v["cite"], [r for r, _ in waiting])
    pending = []
    for rule, scope in waiting:
        vrec = copy.copy(world.gl)
        vrec.rules = [rule]
        tentative = dict(act_point(act), at=at)
        tentative.update(dict((a, scope[a]) for a in requires_stamps(scope)))
        if GL.decide(tentative, vrec)["verdict"] == GL.ALLOW:
            pending.append(rule)
    if pending:
        return ("nch", "the view's list holds the point only under %s, which waits for the stamps" % ", ".join(pending), pending)
    return ("no", "no rule of the view's own list holds the point (%s)" % v["cite"], [r for r, _ in waiting])


def early_answer(world, view, act, at, whole=None):
    """The view's early answer: its cells per check and its word. Returned and never the decision."""
    entries = rule_list(world, view, at)
    here = module_cells(world, view_positions(world, view, at), act)
    whole = whole or module_cells(world, whole_positions(world, at), act)
    cells = {}
    for c in CHECKS:
        cells[c] = read_cell(c, here[c], whole[c])
    cells["c7"] = ("nch", "the line position is the writer's alone (L10)")
    r_state, r_why, waiting = region_half(world, entries, act, at)
    cells["c5region"] = (r_state, r_why)
    no = [c for c in CHECKS if cells[c][0] == "no"]
    nch = [c for c in CHECKS if cells[c][0] == "nch"]
    return {"cells": cells, "word": "no" if no else "no-refusal", "no": no, "not_here": nch, "waiting": waiting, "rules": [r for r, _, _ in entries]}


# ---------------------------------------------------------------------------------------------------------------------------------- the stamp

def stamp_view(world, view, act, at, whole=None):
    entries = rule_list(world, view, at)
    held = [e for e in held_events(world, view) if e["pos"] < at]
    return {"view": view, "hash": list_hash(entries), "line": at, "rules": [r for r, _, _ in entries], "held": len(held), "early": early_answer(world, view, act, at, whole)}


def stamp_text(s):
    return "stamp:%s:%s:%d" % (s["view"], s["hash"][:12], s["line"])


# NOTE[CC8] required stamps reach the loop as ONE coordinate per stamped-class rule (the class when every listed stamp is current): the loop tests one value in a class and is not edited; WHAT for mtr
def read_required(world, carried, at):
    """-> (axes, rows): for each rule in force at the line that names a stamps axis, the class of views it names, and for EVERY listed view the stamp the act carries: present, from no later line, and equal to the view's
    rule list at the line. axes: {axis: the coordinate handed to the loop}. rows: [(rule, view, state)] with state one of current, stamp-missing, stamp-stale, stamp-from-a-later-line, stamp-twice."""
    axes, rows = {}, []
    for rule in world.gl.rules:
        seg, scope = segment_at(world, rule, at)
        if seg is None:
            continue
        for axis in requires_stamps(scope):
            cls = scope[axis]
            listed = [m for m in world.gl.store.ask_term(cls, axis)["members"] if m in world.decl]
            ok = True
            for v in listed:
                got = [s for s in carried if s["view"] == v]
                if not got:
                    state = STAMP_MISSING
                elif len(got) > 1:
                    state = STAMP_TWICE
                elif got[0]["line"] > at:
                    state = STAMP_LATER
                else:
                    now = list_hash(rule_list(world, v, at))
                    stale = got[0]["hash"] != now  # PLANT-3-SITE
                    state = STAMP_STALE if stale else "current"
                rows.append((rule, v, state))
                ok = ok and state == "current"
            axes[axis] = cls if ok else LACKING
    return axes, rows


def process(world, act, carried=None):
    """THE STAMPER'S WHOLE RUN FOR ONE PROPOSED ACT. carried None: the act climbs to the depth the body's duty row in force names (the terminal view alone where none is in force) and the stamps made are what it carries; else the stamps the
    act already carries (crafted or from an earlier read).
    -> {relevant, climb (the whole declared climb), stamped (the views stamped), depth, made, stamps (carried), findings, required, loop_act, verdict, line, refused_by_name}. The verdict is the loop's and only the loop's."""
    at = act_line_position(world, act)
    relevant = relevant_views(world, act)
    steps, duty = stamp_depth(world, at)
    order = climb(world, act)
    stamped = stamped_views(world, act, at, steps)
    whole = module_cells(world, whole_positions(world, at), act)
    kept, kept_why = record_mark(world, act, at)
    made = []
    for v in stamped:
        s = stamp_view(world, v, act, at, whole)
        s["kept"], s["kept_why"] = kept, kept_why  # PLANT-R2-3-SITE
        made.append(s)
    stamps = made if carried is None else list(carried)
    findings = []
    owed = owed_plain(world, act, at, plain_steps(world, at))
    for v in [act["view"]] + sorted(declared_above(world, act["view"])):
        if v in owed and not [s for s in stamps if s["view"] == v]:
            findings.append((STAMP_MISSING, v, "the view is owed a stamp (the depth %d, or a rule's required stamps) and the act carries none" % plain_steps(world, at)))
    if carried is None:
        for v in stamped:
            if v not in owed:
                findings.append((STAMP_BEYOND, v, "the view is stamped beyond the depth %d the duty row in force names (none in force: the terminal view alone)" % plain_steps(world, at)))
    for s in stamps:
        if s["view"] in world.decl and s["line"] <= at and s["hash"] != list_hash(rule_list(world, s["view"], at)):
            findings.append((STAMP_STALE, s["view"], "the stamp's hash (line %d) differs from the view's rule list at line %d" % (s["line"], at)))
    axes, required = read_required(world, stamps, at)
    loop_act = dict(act_point(act), at=at)
    loop_act.update(axes)
    verdict = GL.decide(loop_act, world.gl)
    named = []
    if verdict["verdict"] == GL.REFUSE:
        for rule, ans in verdict["read"]:
            failed = [a for a, ok in ans.items() if not ok]
            if failed and all(a.startswith(STAMPS_AXIS) for a in failed):
                named += [(state, view, rule) for r, view, state in required if r == rule and state != "current"]
    return {"act": act, "line": at, "relevant": relevant, "climb": order, "stamped": stamped, "depth": steps, "duty": duty, "kept": kept, "kept_why": kept_why, "stamps": stamps, "made": made, "findings": findings, "required": required,
            "loop_act": loop_act, "verdict": verdict, "refused_by_name": named, "whole": whole, "holding": holding_stamp_rules(world, act, at)}


def decide_without_stamps(world, act):
    """The loop's verdict over the four axes alone, the stamps left out: what 'never the decision' is read against."""
    return GL.decide(dict(act_point(act), at=act_line_position(world, act)), world.gl)


# ---------------------------------------------------------------------------------------------------------------------------------- lifecycle 10, steps 7 to 10

def lifecycle_rows():
    return dict((int(r["step"]), r) for r in SC.read_scenario_file(SC.LIFECYCLE) if r["lifecycle"] == "10")


def key_until_now():
    """{step: the status GL1's maps give the cell}, read from GL1's evidence folder (read only): the maps overlaid in GL1's own order, the cell 'act L10 <step>' (lifecycle 10 of the lifecycle file)."""
    paths = [p for p in (SC.map_paths() if SC.evidence_dir() else []) if os.path.exists(p)]
    if not paths:
        return {}
    texts = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            texts.append(fh.read())
    cells = SC.overlay(*texts)
    return dict((step, cells[("act", "L10", str(step))][4]) for step in (7, 8, 9, 10) if ("act", "L10", str(step)) in cells)


_LIFE = {}


def lifecycle_runs(mode="ceiling"):
    """-> [(step, description, result)]: steps 7 to 10 of lifecycle 10 in the scratch world, the crafted actor A being eve (an executive), V2 = V-EXECUTIVES nested in V1 = V-WORKFORCE. mode 'ceiling' (re-cut 1's reading: every parent
    climbed) or 'floor' (no duty row in force: the terminal view alone, and the stamps a rule's required stamps name)."""
    if mode not in _LIFE:
        _LIFE[mode] = _lifecycle_runs(mode)
    return list(_LIFE[mode])


def _lifecycle_runs(mode):
    base = scratch_world()
    p = duty_marks(base)[mode]
    q = base.position_of(GL.RETIRE, "R4") - 1                      # the line before R4's retirement row: a copy of V2 read before the rule list changed
    out = []
    a7 = make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=p)
    out.append((7, "SESSION-OPEN then an act of a stamped class: the act climbs to the depth in force; the views it stamps are the stamps it carries", process(base, a7)))
    stale = stamp_view(base, "V-EXECUTIVES", a7, q)
    cur = stamp_view(base, "V-WORKFORCE", a7, p)
    out.append((8, "V2's rule list changed at an earlier line (R4 retired) and V2 stamped from a copy read before it", process(base, a7, carried=[stale, cur])))
    a9 = make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS", at=p)
    out.append((9, "an act of a stamped class whose rule RS names required stamps {V1, V2}: V2's stamp and none of V1's", process(base, a9, carried=[stamp_view(base, "V-EXECUTIVES", a9, p)])))
    deep = scratch_world(BASE_LINKS + (("V-WORKFORCE", "V-OS"),))
    a10 = make_act("eve", "publish", "policy-document", view="V-EXECUTIVES", cite="R2", at=duty_marks(deep)[mode])
    out.append((10, "an act no allowed region holds, carrying the stamps the depth gives (V-EXECUTIVES, V-WORKFORCE, V-OS at the ceiling)", process(deep, a10)))
    return out


def clear_caches():
    """Forget every world and run held in this process, so a second run starts from the files."""
    _WORLDS.clear()
    _LIFE.clear()


def verdict_word(text):
    return text.strip().split(" ")[0].split("(")[0]


# ---------------------------------------------------------------------------------------------------------------------------------- the report

def cells_text(early):
    return " ".join("%s=%s" % (c, SHORT[early["cells"][c][0]]) for c in CHECKS)


def result_lines(res, indent="   "):
    out = []
    a = res["act"]
    out.append("%sact: %s %s %s -> %s%s at line %d, terminal view %s" % (indent, a["actor"], a["operation"], a["object"], a["target"], (", cites " + a["cite"]) if a.get("cite") else "", res["line"], a["view"]))
    out.append("%srelevant views (the view regions that hold the point): %s" % (indent, ", ".join(sorted(res["relevant"])) or "none"))
    out.append("%sthe declared climb (terminal first, then every declared parent): %s" % (indent, " -> ".join(res["climb"])))
    out.append("%sthe depth the body's duty row in force names at line %d: %d step(s) (%s); stamped: %s" % (indent, res["line"], res["depth"], ", ".join("%s: %d" % d for d in res["duty"]) or "no duty row in force: the terminal view alone", " -> ".join(res["stamped"])))
    off = sorted(set(res["relevant"]) - set(res["climb"]))
    out.append("%srelevant and not on the climb (stamp nothing here): %s" % (indent, ", ".join(off) or "none"))
    for s in res["stamps"]:
        e = s["early"]
        mark = ("KEPT (%s)" % res["kept_why"]) if s.get("kept") else ("NOT KEPT (%s)" % res["kept_why"]) if "kept" in s else "kept: not read (a carried stamp)"
        out.append("%sstamp %s  view=%s  hash=%s  line=%d  rules=%s  held=%d  %s" % (indent, stamp_text(s), s["view"], s["hash"][:16], s["line"], ",".join(s["rules"]) or "none", s["held"], mark))
        out.append("%s   early answer: %s  [%s]" % (indent, e["word"], cells_text(e)))
        if e["no"]:
            out.append("%s   its NO: %s" % (indent, "; ".join("%s: %s" % (c, e["cells"][c][1]) for c in e["no"])))
    for state, view, why in res["findings"]:
        out.append("%sfinding: %s %s (%s)" % (indent, state, view, why))
    for rule, view, state in res["required"]:
        if rule in res["holding"]:
            out.append("%srequired by %s (a rule whose region holds the point): %s %s" % (indent, rule, view, state))
    v = res["verdict"]
    out.append("%sthe loop: %s" % (indent, GL.verdict_line(v)))
    for state, view, rule in res["refused_by_name"]:
        out.append("%sREFUSED BY NAME: %s of %s (rule %s requires it)" % (indent, state, view, rule))
    return out


def stamps_text():
    """STAMPS.txt: the file mtr's designed check reads by eye. Deterministic."""
    world = scratch_world()
    out = ["# AWIG-CC8 the stamper over the scratch world (%d lines; the reader's views and rules, with the rows this module adds)" % len(world.lines),
           "# views of the climb: V2 = V-EXECUTIVES (the terminal view), V1 = V-WORKFORCE (its declared parent); the crafted actor A = eve (an executive)",
           "# rule lines: " + "; ".join("%s decided %s retired %s" % (r, ",".join(str(p) for p, k in world.gl.life[r] if k == GL.DECIDE), ",".join(str(p) for p, k in world.gl.life[r] if k == GL.RETIRE) or "never") for r in world.gl.rules)]
    out += ["", "== 1. ONE ACT'S CLIMB, FROM ITS TERMINAL VIEW TO EVERY PARENT, EACH STAMP (id, hash, line)"]
    a = make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2")
    out += result_lines(process(world, a))
    out += ["", "== 2. THE ACT MISSING V1's REQUIRED STAMP (RS requires {V-EXECUTIVES, V-WORKFORCE}); the same act with both stamps, and with V2's stamp stale"]
    p = world.next_position()
    q = world.position_of(GL.RETIRE, "R4") - 1
    a2 = make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS")
    out.append("   -- with both stamps")
    out += result_lines(process(world, a2))
    out.append("   -- carrying V2's stamp and none of V1's")
    out += result_lines(process(world, a2, carried=[stamp_view(world, "V-EXECUTIVES", a2, p)]))
    out.append("   -- carrying V2's stamp read at line %d (before R4's retirement) and V1's current stamp" % q)
    out += result_lines(process(world, a2, carried=[stamp_view(world, "V-EXECUTIVES", a2, q), stamp_view(world, "V-WORKFORCE", a2, p)]))
    out += ["", "== 3. THE ACT A VIEW ANSWERS NO WHILE A RULE OUTSIDE THE VIEW HOLDS IT: ALLOWED BY THE LOOP, THE STAMP KEPT"]
    a3 = make_act("eve", "read", "policy-document", view="V-EXECUTIVES", cite="R1")
    r3 = process(world, a3)
    out += result_lines(r3)
    bare = decide_without_stamps(world, a3)
    out.append("   the loop over the four axes alone, the stamps left out: %s cite=%s (equal to the verdict above: %s)" % (bare["verdict"], bare["cite"], (bare["verdict"], bare["cite"]) == (r3["verdict"]["verdict"], r3["verdict"]["cite"])))
    out += ["", "== 4. LIFECYCLE 10, STEPS 7 TO 10, EACH BESIDE ITS FILE'S VERDICT (GL1's maps overlaid: KEY(operation) for steps 7 to 9, MAPPED for step 10)"]
    file_rows = lifecycle_rows()
    was = key_until_now()
    diffs = []
    for step, desc, res in lifecycle_runs():
        fr = file_rows[step]
        mine = res["verdict"]["verdict"]
        same = verdict_word(fr["verdict"]) == mine
        out.append("-- step %d: %s" % (step, desc))
        out.append("   until now (GL1): %s   |   file verdict: %s (cited %s)   |   the loop with the stamps: %s cite=%s   |   %s" % (was.get(step, "not listed apart"), fr["verdict"], fr["cited"], mine, res["verdict"]["cite"], "AGREE" if same else "DIFFER"))
        out += result_lines(res)
        if not same:
            diffs.append(step)
    out.append("")
    out.append("differences for mtr's word: %s" % (", ".join("step %d" % s for s in diffs) if diffs else "none (the verdict word agrees for steps 7, 8, 9 and 10; the file cites laws and the loop cites the rule that holds the point: a difference of form)"))
    return "\n".join(out) + "\n"


def lifecycle_tsv():
    file_rows = lifecycle_rows()
    was = key_until_now()
    out = ["step\tuntil_now\tfile_verdict\tfile_cited\tloop_verdict\tloop_cite\tagree\tstamps\tfindings\trefused_by_name"]
    for step, _, res in lifecycle_runs():
        fr = file_rows[step]
        mine = res["verdict"]["verdict"]
        out.append("\t".join([str(step), was.get(step, "-"), fr["verdict"], fr["cited"], mine, res["verdict"]["cite"], "yes" if verdict_word(fr["verdict"]) == mine else "NO",
                              " ".join(stamp_text(s) for s in res["stamps"]) or "-", "; ".join("%s %s" % (a, b) for a, b, _ in res["findings"]) or "-",
                              "; ".join("%s %s (%s)" % t for t in res["refused_by_name"]) or "-"]))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- RE-CUT 2: the report, the duty key, the second readings

def recut1_lifecycle():
    """{step: (loop verdict, loop cite)} as re-cut 1 recorded them (its LIFECYCLE-10.tsv, read only); {} where the file is absent."""
    root = os.path.join(REPO, "planning", "evidence")
    hits = sorted(os.path.join(root, d, "LIFECYCLE-10.tsv") for d in os.listdir(root) if d.startswith("AWIG-CC8-THE-STAMPER-RE-CUT-1-") and os.path.exists(os.path.join(root, d, "LIFECYCLE-10.tsv")))
    if not hits:
        return {}
    with open(hits[0], encoding="utf-8") as fh:
        rows = [ln.rstrip("\n").split("\t") for ln in fh][1:]
    return dict((int(r[0]), (r[4], r[5])) for r in rows)


def recut1_reading(links, act_args):
    """RE-CUT 1's reading of an act, kept for comparison: the plain world (no duty row anywhere), every view of the declared climb stamped whatever the depth.
    -> [(view, hash, early word, the cell states of the early answer)]."""
    w = scratch_world(links, duty=None)
    at = w.next_position()
    a = make_act(*act_args[:3], view=act_args[3], cite=act_args[4], at=at)
    return [(s["view"], s["hash"], s["early"]["word"], tuple((c, s["early"]["cells"][c][0]) for c in sorted(s["early"]["cells"]))) for s in (stamp_view(w, v, a, at) for v in climb(w, a))]


def ceiling_reading(links, act_args):
    """The same act in the ladder world at the ceiling (the end of the record, the widest duty row in force), read the same way."""
    w = scratch_world(links)
    a = make_act(*act_args[:3], view=act_args[3], cite=act_args[4], at=duty_marks(w)["ceiling"])
    r = process(w, a)
    return [(s["view"], s["hash"], s["early"]["word"], tuple((c, s["early"]["cells"][c][0]) for c in sorted(s["early"]["cells"]))) for s in r["made"]], r


DEEP = BASE_LINKS + (("V-WORKFORCE", "V-OS"),)


def depth_text():
    """STAMPS-DEPTH.txt: the file mtr's designed check reads by eye. Deterministic."""
    deep, base = scratch_world(DEEP), scratch_world()
    m, mb = duty_marks(deep), duty_marks(base)
    out = ["# AWIG-CC8 RE-CUT 2: the stamper's climb to the depth the body's duty row names (scratch world: %d lines; the duty rows DECIDED BY THE OWNER at lines %s)" % (len(base.lines), ", ".join("%s %s" % (r, base.gl.life[r][0][0]) for r in DUTY_RULES)),
           "# the deep world nests V-EXECUTIVES in V-WORKFORCE in V-OS (the master view); the crafted actor A = eve (an executive)",
           "# the line positions an act stands at (deep world): " + "; ".join("%s = %d" % (k, v) for k, v in sorted(m.items(), key=lambda kv: kv[1]))]
    edit = lambda at: make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=at)
    out += ["", "== 1. ONE ACT (eve edit policy-document, terminal view V-EXECUTIVES), THE THREE CLIMBS SIDE BY SIDE: THE FLOOR (no duty row in force), A DEPTH OF ONE STEP, THE CEILING"]
    rows = []
    for label in ("floor", "depth-1", "ceiling"):
        r = process(deep, edit(m[label]))
        rows.append((label, r))
    out.append("   %-8s %-10s %-6s %s" % ("climb", "at line", "steps", "views stamped"))
    for label, r in rows:
        out.append("   %-8s %-10d %-6d %s" % (label, r["line"], r["depth"], " -> ".join(r["stamped"])))
    for label, r in rows:
        out.append("-- %s" % label.upper())
        out += result_lines(r)
    r = process(deep, edit(m["floor-again"]))
    out.append("-- the owner sets the depth back down (his one-step row retired, no row in force) at line %d: depth %d step(s), stamped %s" % (m["floor-again"], r["depth"], " -> ".join(r["stamped"])))
    old = recut1_reading(DEEP, ("eve", "edit", "policy-document", "V-EXECUTIVES", "R2"))
    new, _ = ceiling_reading(DEEP, ("eve", "edit", "policy-document", "V-EXECUTIVES", "R2"))
    out.append("-- the ceiling beside re-cut 1 (every parent climbed, no duty row): re-cut 1 stamps %s; the ceiling stamps %s; the same views, rule-list hashes, early words and cells: %s" % (
        " -> ".join(x[0] for x in old), " -> ".join(x[0] for x in new), "YES" if old == new else "NO"))
    out += ["", "== 2. REQUIRED STAMPS AT THE FLOOR (rule RS requires {V-EXECUTIVES, V-WORKFORCE}; T-B-029 stamps its views at any depth)"]
    rs_act = make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS", at=mb["floor"])
    out.append("-- at the floor, the act climbs alone and both listed views stamp it")
    out += result_lines(process(base, rs_act))
    out.append("-- at the floor, the act carrying V-EXECUTIVES' stamp and none of V-WORKFORCE's")
    out += result_lines(process(base, rs_act, carried=[stamp_view(base, "V-EXECUTIVES", rs_act, mb["floor"])]))
    out.append("-- at the floor, an act no required-stamps rule holds (eve edit policy-document) climbs alone: V-WORKFORCE is not stamped")
    out += result_lines(process(base, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=mb["floor"])))
    out += ["", "== 3. THE RECORD MARK (the record level's floor: a rule's decision and retirement rows and the link rows that place a thing in a class a rule in force names; the record-level duty row names the kind `read`)"]
    marks = [("at the record level's floor", mb["floor"]), ("under the record-level duty row", mb["ceiling"])]
    kinds = [("a rule's decision act (on the draft P1)", make_act("the-os", GL.DECIDE, "P1", view="V-OS")), ("a rule's retirement act", make_act("the-os", GL.RETIRE, "P1", view="V-OS")),
             ("a link placing fay in executives (a class R2 names)", make_act("the-os", PLACE, "fay", target="executives", view="V-OS")),
             ("a link placing fay in interns (a class no rule in force names: R3 is retired)", make_act("the-os", PLACE, "fay", target="interns", view="V-OS")),
             ("an ordinary read (eve read policy-document)", make_act("eve", "read", "policy-document", view="V-EXECUTIVES", cite="R1")),
             ("an ordinary edit (eve edit policy-document)", make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2"))]
    for where, at in marks:
        out.append("-- %s (line %d)" % (where, at))
        for what, a in kinds:
            r = process(base, dict(a, at=at))
            out.append("   %-80s stamps %-16s %s; the loop: %s %s" % (what, ",".join(r["stamped"]), ("KEPT: " + r["kept_why"]) if r["kept"] else "NOT KEPT: " + r["kept_why"], r["verdict"]["verdict"], r["verdict"]["cite"]))
    out += ["", "== 4. LIFECYCLE 10, STEPS 7 TO 10, AT THE FLOOR AND AT THE CEILING, EACH BESIDE ITS FILE'S VERDICT AND RE-CUT 1'S"]
    file_rows, was = lifecycle_rows(), recut1_lifecycle()
    diffs = []
    for mode in ("floor", "ceiling"):
        out.append("-- %s" % mode.upper())
        for step, desc, res in lifecycle_runs(mode):
            mine = (res["verdict"]["verdict"], res["verdict"]["cite"])
            same_file = verdict_word(file_rows[step]["verdict"]) == mine[0]
            same_old = was.get(step) == mine if was else None
            out.append("   step %d: the file %s | re-cut 1 %s | here %s %s | stamped %s | %s | %s" % (step, verdict_word(file_rows[step]["verdict"]), "%s %s" % was[step] if step in was else "not read", mine[0], mine[1], ",".join(res["stamped"]),
                                                                                                   "AGREES WITH THE FILE" if same_file else "DIFFERS FROM THE FILE", "EQUAL TO RE-CUT 1" if same_old else "DIFFERS FROM RE-CUT 1" if same_old is False else "re-cut 1 not read"))
            if not same_file or same_old is False:
                diffs.append((mode, step))
    out.append("")
    out.append("differences for mtr's word: %s" % (", ".join("%s step %d" % d for d in diffs) if diffs else "none (every verdict and cite equals re-cut 1's and every verdict word equals the file's, at the floor and at the ceiling)"))
    return "\n".join(out) + "\n"


def duty_key_tsv():
    """DUTY-KEY.tsv: each duty row of the scratch set, how the stamper reads it, and the lines for mtr's word (a form the frozen words do not give)."""
    w = scratch_world()
    out = ["item\twhat the scratch set writes\thow the stamper reads it\tstatus"]
    for rule in DUTY_RULES:
        life = w.gl.life[rule]
        sc = w.gl.scope[rule]
        axis = DEPTH_AXIS if DEPTH_AXIS in sc else RECORD_AXIS
        mem = outcome_members(w, axis, sc[axis])
        out.append("\t".join([rule, "scope rows: actor=%s operation=%s object=%s target=%s %s=%s (members: %s); %s by %s at line %s%s" % (sc["actor"], sc["operation"], sc["object"], sc["target"], axis, sc[axis], ", ".join(mem),
                                                                                                                               GL.DECIDE, OWNER, life[0][0], ("; %s at line %d" % (GL.RETIRE, life[1][0])) if len(life) > 1 else ""),
                              ("the rule in force at the act's line (the loop's own reading, L3, L10); its actor class holds the body; depth = %d, the count of the steps its outcome class holds" % len(set(mem))) if axis == DEPTH_AXIS
                              else "the rule in force at the act's line; its actor class holds the body; the kinds of act it names: %s" % ", ".join(mem), "READ"]))
    out += [
        "the unit of a depth\tno word of design/79 v0.35, the ledger v0.20 or the side file v0.4 entry 7 names a unit for a step up the declared nesting or a number\tthe depth is the COUNT of the step things (%s) the duty row's outcome class holds; a class that holds a view id is refused by name (%s), one that holds anything else that is no step is refused (%s)\tFOR-MTR-WORD" % (", ".join(STEPS), DEPTH_AS_VIEWS, DEPTH_NOT_STEPS),
        "the outcome of a duty row\tC16 puts an obligation's outcome apart from its scope; the loop has no outcome row kind, so the outcome class is stored as a scope row on a situation axis (%s, %s), as GL1 stores T-B-029's stamps axis\tread from the scope row; the loop is not edited\tFOR-MTR-WORD" % (DEPTH_AXIS, RECORD_AXIS),
        "the body's operations\tthe operations %s and %s and the class %s are names of this scratch set; they are not members of all-operations, so no scratch view's rule list holds a duty row and re-cut 1's hashes stand\tthe duty rows are found by their outcome axis and by their actor class holding the body (%s)\tFOR-MTR-WORD" % (STAMP_OP, RECORD_OP, ALL_ACTS, RD.OS_VIEWER),
        "several depth rows in force\tthe owner's rows widen above the floor (archi :9604 (2)) and may be set back down to it by a later row (:9605, Reading A)\tthe widest depth in force wins; a retired row leaves the next widest, or none: the floor\tREAD",
        "the kind of a link row\tthe floor names the link rows that place a thing in a class a rule in force names on an axis; this set writes the act of that kind as the operation %s, with the class as its target\tkept where a rule in force (a duty row of the body left out) names the target class on an axis of its scope\tFOR-MTR-WORD" % PLACE,
        "the kind of any other act\ta record-level duty row names kinds of act\tthe kind is the act's operation; the mark does not read the verdict (a refusal is a row too, L18)\tREAD",
        "who decides a duty row\tevery duty decision row of this set is made by `%s`; the constraint that only the owner may (archi :9606) is a z row of the next standing version, not a row of this set\tnot read by the stamper; checked on the scratch rows (R2-A2 vi)\tREAD" % OWNER,
        "the lifecycle words\tthe scratch world writes a rule's decision as approve-rule and its end as an approve-rule row with the detail existence 0 only; the reader's own decide and retire events of a rule are written so in a copy of the rows (mtr :9593 (5), archi :9775)\tthe loop and the checks module read that one word and that one detail\tREAD",
    ]
    return "\n".join(out) + "\n"


def owner_decides_every_duty_row(world):
    """The scratch rows: every decision and retirement row of a duty rule is made by the owner (read from the lines)."""
    bad = []
    for pos, ln in enumerate(world.lines, 1):
        row, _, _ = line_form.decode_line(ln, world.table)
        obj = row["object"].value if isinstance(row["object"], line_form.Detailed) else row["object"]          # NOTE[RT1-S3] an end row carries its detail on the object piece
        if obj in DUTY_RULES and row["action"] == GL.DECIDE and row["actor"] != OWNER:
            bad.append((pos, row["actor"]))
    return bad


def duty_rows_in_no_view_list(world):
    """-> [(view, position, rule)]: a duty rule that lies inside a scratch view's region at some position (none: the scratch set keeps the duty rows out of every rule list, so re-cut 1's hashes stand)."""
    found = []
    marks = duty_marks(world)
    for v in world.views:
        for at in sorted(set(marks.values())):
            found += [(v, at, r) for r, _, _ in rule_list(world, v, at) if r in DUTY_RULES]
    return found


PLAIN_ACTS = (("eve", "edit", "policy-document", "V-EXECUTIVES", "R2"), ("ann", "read", "policy-document", "V-WORKFORCE", "R1"), ("eve", "read", "policy-document", "V-EXECUTIVES", "R1"),
              ("cara", "read", "policy-document", "V-WORKFORCE", "R1"), ("eve", "publish", "handbook", "V-EXECUTIVES", "RS"), ("eve", "publish", "policy-document", "V-EXECUTIVES", "R2"))


def check_r2():
    """-> [(id, ok, text)] the checks A2 (i) to (vi) of RE-CUT 2 (ids R2-A2(i) ...)."""
    if "r2" not in _CHECKED:
        _CHECKED["r2"] = _check_r2()
    return list(_CHECKED["r2"])


def _check_r2():
    res = []
    deep, base = scratch_world(DEEP), scratch_world()
    m, mb = duty_marks(deep), duty_marks(base)
    # (i) the floor
    bad, n = [], 0
    for w, marks in ((base, mb), (deep, m)):
        for key in ("floor", "floor-again"):
            for args in PLAIN_ACTS:
                a = make_act(*args[:3], view=args[3], cite=args[4], at=marks[key])
                r = process(w, a)
                n += 1
                want = sorted(owed_plain(w, a, marks[key], 0))
                if sorted(r["stamped"]) != want or r["depth"] != 0 or r["duty"] or STAMP_BEYOND in [f[0] for f in r["findings"]]:
                    bad.append((key, args, r["stamped"], want))
                if not (set(r["stamped"]) >= {args[3]}) or (args[4] != "RS" and r["stamped"] != [args[3]]):
                    bad.append(("not the terminal view alone", key, args, r["stamped"]))
    res.append(("R2-A2(i)", not bad, "%d acts at the floor (no duty row in force, and again after the owner retired his row): the terminal view alone stamps, plus the views a holding rule's required stamps name (a second route, owed_plain); reds: %s" % (n, bad or "none")))
    # (ii) the depth
    bad = []
    one = process(deep, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=m["depth-1"]))
    if one["stamped"] != ["V-EXECUTIVES", "V-WORKFORCE"] or one["depth"] != 1 or "V-OS" in one["stamped"]:
        bad.append(("one step", one["stamped"]))
    top = process(deep, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=m["ceiling"]))
    if top["stamped"] != climb(deep, top["act"]) or top["depth"] != CEILING_STEPS:
        bad.append(("ceiling", top["stamped"]))
    for args in PLAIN_ACTS:
        old = recut1_reading(DEEP, args)
        new, _ = ceiling_reading(DEEP, args)
        if old != new:
            bad.append(("the ceiling differs from re-cut 1", args))
    for w, marks in ((base, mb), (deep, m)):
        for key, at in marks.items():
            if stamp_depth(w, at)[0] != plain_steps(w, at):
                bad.append(("depth, second route", key, stamp_depth(w, at)[0], plain_steps(w, at)))
    try:
        wv = scratch_world(BASE_LINKS, "as-views")
        stamp_depth(wv, duty_marks(wv)["depth-1"])
        bad.append(("a depth read as a list of view ids was not refused",))
    except StampRefused as e:
        if e.name != DEPTH_AS_VIEWS:
            bad.append(("refused under another name", e.name))
    res.append(("R2-A2(ii)", not bad, "one step: %s; the ceiling: %s (the same views, hashes, early words and cells as re-cut 1's full climb for %d acts); the depth read a second way at every mark; a depth class holding a view id refused by name (%s); reds: %s" % (
        " -> ".join(one["stamped"]), " -> ".join(top["stamped"]), len(PLAIN_ACTS), DEPTH_AS_VIEWS, bad or "none")))
    # (iii) required stamps at any depth
    bad = []
    names = lambda r: sorted(set((s_, v) for s_, v, _ in r["refused_by_name"]))
    for key in ("floor", "depth-1", "ceiling"):
        at = mb[key]
        a = make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS", at=at)
        full = process(base, a)
        miss = process(base, a, carried=[stamp_view(base, "V-EXECUTIVES", a, at)])
        if not (set(full["stamped"]) >= {"V-EXECUTIVES", "V-WORKFORCE"} and (full["verdict"]["verdict"], full["verdict"]["cite"]) == (GL.ALLOW, "RS")):
            bad.append((key, "both listed views must stamp and the act stand", full["stamped"], full["verdict"]["cite"]))
        if not (miss["verdict"]["verdict"] == GL.REFUSE and names(miss) == [(STAMP_MISSING, "V-WORKFORCE")]):
            bad.append((key, "the missing stamp must be refused by name", names(miss)))
    res.append(("R2-A2(iii)", not bad, "at the floor, at one step and at the ceiling an act whose rule names {V-EXECUTIVES, V-WORKFORCE} is stamped by both and allowed citing RS, and without V-WORKFORCE's stamp refused by name (%s); reds: %s" % (STAMP_MISSING, bad or "none")))
    # (iv) the record mark
    bad = []
    spec = [("decision", make_act("the-os", GL.DECIDE, "P1", view="V-OS"), True, True), ("retirement", make_act("the-os", GL.RETIRE, "P1", view="V-OS"), True, True),
            ("link into a named class", make_act("the-os", PLACE, "fay", target="executives", view="V-OS"), True, True), ("link into an unnamed class", make_act("the-os", PLACE, "fay", target="interns", view="V-OS"), False, False),
            ("ordinary read", make_act("eve", "read", "policy-document", view="V-EXECUTIVES", cite="R1"), False, True), ("ordinary edit", make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2"), False, False)]
    for label, a, at_floor, under_row in spec:
        for where, at, want in (("floor", mb["floor"], at_floor), ("record-level row", mb["ceiling"], under_row)):
            r = process(base, dict(a, at=at))
            if r["kept"] != want or any(s_["kept"] != want for s_ in r["made"]) or not r["made"]:
                bad.append((label, where, r["kept"], want))
    res.append(("R2-A2(iv)", not bad, "at the record level's floor a rule's decision and retirement acts and a link into a class a rule names are KEPT, an ordinary act and a link into an unnamed class NOT KEPT; under the record-level duty row naming `read` the ordinary read is KEPT and the ordinary edit is not; every stamp of an act carries its mark; reds: %s" % (bad or "none")))
    # (v) no verdict moves
    bad = []
    file_rows, was = lifecycle_rows(), recut1_lifecycle()
    for mode in ("floor", "ceiling"):
        for step, _, r in lifecycle_runs(mode):
            got = (r["verdict"]["verdict"], r["verdict"]["cite"])
            if verdict_word(file_rows[step]["verdict"]) != got[0] or (was and was.get(step) != got):
                bad.append((mode, step, got, file_rows[step]["verdict"], was.get(step)))
    for args in PLAIN_ACTS:
        got = []
        for w, marks in ((base, mb),):
            for key in marks:
                a = make_act(*args[:3], view=args[3], cite=args[4], at=marks[key])
                r = process(w, a)
                got.append((key, r["verdict"]["verdict"], r["verdict"]["cite"]))
        if len(set((v_, c_) for _, v_, c_ in got)) != 1:
            bad.append(("an act's verdict moved with the depth", args, got))
    res.append(("R2-A2(v)", not bad, "lifecycle 10 steps 7 to 10 give re-cut 1's verdict and cite and the file's verdict word at the floor and at the ceiling; %d acts give one verdict at every depth; no decision reads a depth; reds: %s" % (len(PLAIN_ACTS), bad or "none")))
    # (vi) twice, the scratch rows, the sources
    t1, k1 = depth_text(), duty_key_tsv()
    clear_caches()
    t2, k2 = depth_text(), duty_key_tsv()
    own = owner_decides_every_duty_row(scratch_world())
    inl = duty_rows_in_no_view_list(scratch_world(DEEP))
    res.append(("R2-A2(vi)", t1 == t2 and k1 == k2 and not own and not inl, "two runs byte-equal (STAMPS-DEPTH %d bytes, DUTY-KEY %d bytes); every duty decision row of the scratch set is the owner's (reds: %s); no duty row lies in any scratch view's rule list (%s); the checks module, the loop and the reader are loaded by path and run, never edited" % (len(t1), len(k1), own or "none", inl or "none")))
    return res


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

def plain_rule_list(world, view, at):
    """The rule list found a second way: the lifecycle rows read straight (the last decide or retire at or before the line, a retirement closing the rule), and containment by member sets read from the lines."""
    scan = world.rd.scan
    decl = world.decl[view]
    out = []
    for rule in world.gl.rules:
        rows = world.gl.life[rule]
        active = None
        for i, (pos, kind) in enumerate(rows):
            if kind == GL.DECIDE and pos + 1 <= at:
                nxt = rows[i + 1][0] if i + 1 < len(rows) else None
                if nxt is None or at <= nxt:
                    active = pos
        if active is None:
            continue
        scope = dict(world.gl.versions[rule])[active]
        if any(b not in decl.segments and all(scope.get(a) is not None and (a, scope[a]) in scan and (a, c) in scan and scan[(a, scope[a])] <= scan[(a, c)] for a, c in decl.boxes[b].items()) for b in decl.box_ids):
            out.append((rule, scope, active + 1))
    return out


def no_check_copy(src):
    """-> [finding]: the stamper holds no copy of a check. Read from the source: the words module is not loaded here, no function is named like a check or like a function of the checks module, and no check's text is repeated."""
    tree = ast.parse(src)
    finds = []
    rc_names = set(k for k, v in vars(RC).items() if isinstance(v, types.FunctionType) and v.__module__ == RC.__name__) - {"_load", "main"}       # the loader and the command line are shared plumbing, not checks
    check_texts = set(RC.CHECK_NAMES.values())
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and (n.name in rc_names or re.match(r"^(c[0-9]|check_[0-9]|l25|c06)", n.name)):
            finds.append("a function named %s, like a check of the checks module" % n.name)
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            if "constitution/" + "words.py" in n.value:
                finds.append("the words module is loaded by the stamper: a check written here would be a copy")
            if n.value in check_texts:
                finds.append("the text of a check is repeated: %r" % n.value)
    return sorted(set(finds))


_CHECKED = {}          # a run of the checks is kept for the process (the worlds are rebuilt inside the checks that clear them); a planted copy is its own module and keeps its own


def check_all():
    """-> [(id, ok, text)] the checks A2 (i) to (vi) of re-cut 1 and R2-A2 (i) to (vi) of re-cut 2."""
    if "all" not in _CHECKED:
        _CHECKED["all"] = _check_all()
    return list(_CHECKED["all"])


def _check_all():
    res = []
    world = scratch_world()
    here_src = open(os.path.abspath(__file__), encoding="utf-8").read()
    # (i) the climb
    p = world.next_position()
    bad, rows = [], 0
    for actor, op, obj, cite, view in (("eve", "edit", "policy-document", "R2", "V-EXECUTIVES"), ("ann", "read", "policy-document", "R1", "V-EXECUTIVES"), ("eve", "read", "policy-document", "R1", "V-WORKFORCE"),
                                       ("cara", "read", "policy-document", "R1", "V-WORKFORCE"), ("eve", "publish", "handbook", "RS", "V-EXECUTIVES")):
        a = make_act(actor, op, obj, view=view, cite=cite)
        r = process(world, a)
        want = [view] + sorted(declared_above(world, view))
        rows += 1
        if sorted(r["climb"]) != sorted(want) or [s["view"] for s in r["stamps"]] != r["climb"]:
            bad.append((view, r["climb"], want))
        for s in r["stamps"]:
            if s["hash"] != list_hash(plain_rule_list(world, s["view"], r["line"])) or s["line"] != r["line"] or s["view"] not in r["relevant"]:
                bad.append(("stamp", s["view"], s["hash"][:12]))
    multi = scratch_world(BASE_LINKS + (("V-EXECUTIVES", "V-OS"),))
    rm = process(multi, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2"))
    if sorted(rm["climb"]) != ["V-EXECUTIVES", "V-OS", "V-WORKFORCE"]:
        bad.append(("two parents", rm["climb"]))
    try:
        cyc = scratch_world(BASE_LINKS + (("V-WORKFORCE", "V-EXECUTIVES"),))
        process(cyc, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2"))
        bad.append(("a nesting cycle was climbed",))
    except StampRefused as e:
        if e.name != NESTING_CYCLE:
            bad.append(("cycle", e.name))
    res.append(("A2(i)", not bad, "%d acts climbed from the terminal view to every declared parent (a second route for ancestors and for the rule list's hash); two parents both climbed; a cycle refused by name; reds: %s" % (rows, bad or "none")))
    # (ii) the one module
    a = make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2")
    r = process(world, a)
    at = r["line"]
    diff = []
    for s in r["made"]:
        v = s["view"]
        held = set(e["pos"] for e in RD.select_scan(world.rd, world.decl[v]))
        plain = [pos for pos in range(1, at) if pos not in world.event_pos or pos in held]
        cand, n = candidate_of(world, plain, a)
        rep = RC.run_checks(cand)
        for c in CHECKS:
            if c in ("c7", "c5region"):
                continue
            st = {RC.PASS: "yes", RC.NOTCHK: "nch", RC.NA: "na"}.get(rep.cells[n][c])
            got = s["early"]["cells"][c][0]
            if st is not None and st != got:
                diff.append((v, c, st, got))
            if st is None and got not in ("no", "nch"):
                diff.append((v, c, "refused", got))
    exec_c2 = r["made"][0]["early"]["cells"]["c2"][0]
    os_stamp = stamp_view(world, "V-OS", a, at)
    lacking_ok = exec_c2 == "nch" and os_stamp["early"]["cells"]["c2"][0] == "yes"
    c7_ok = all(s["early"]["cells"]["c7"][0] == "nch" for s in r["made"])
    res.append(("A2(ii)", not diff and lacking_ok and c7_ok, "each view's cells equal the checks module over the rows an independent selection gives; a check whose rows the view lacks reads not-here (V-EXECUTIVES c2 %s, V-OS c2 %s); check 7 reads not-here in every view; differences: %s" % (exec_c2, os_stamp["early"]["cells"]["c2"][0], diff or "none")))
    # (iii) never the decision
    a3 = make_act("eve", "read", "policy-document", view="V-EXECUTIVES", cite="R1")
    r3 = process(world, a3)
    first = r3["made"][0]["early"]
    bare = decide_without_stamps(world, a3)
    ok3 = first["cells"]["c5region"][0] == "no" and r3["verdict"]["verdict"] == GL.ALLOW and r3["verdict"]["cite"] == "R1" and (bare["verdict"], bare["cite"]) == (r3["verdict"]["verdict"], r3["verdict"]["cite"]) and len(r3["stamps"]) == 2
    res.append(("A2(iii)", ok3, "V-EXECUTIVES answers NO to an executive's read (its own rule list holds %s, R1 lies outside it); the loop ALLOWs it citing %s; the stamps are kept (%d); the loop without the stamps says the same" % (",".join(first["rules"]), r3["verdict"]["cite"], len(r3["stamps"]))))
    # (iv) the required stamps
    a4 = make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS")
    q = world.position_of(GL.RETIRE, "R4") - 1
    p = world.next_position()
    full = process(world, a4)
    miss = process(world, a4, carried=[stamp_view(world, "V-EXECUTIVES", a4, p)])
    stale = process(world, a4, carried=[stamp_view(world, "V-EXECUTIVES", a4, q), stamp_view(world, "V-WORKFORCE", a4, p)])
    later = process(world, a4, carried=[dict(stamp_view(world, "V-EXECUTIVES", a4, p), line=p + 5), stamp_view(world, "V-WORKFORCE", a4, p)])
    twice = process(world, a4, carried=[stamp_view(world, "V-EXECUTIVES", a4, p), stamp_view(world, "V-EXECUTIVES", a4, p), stamp_view(world, "V-WORKFORCE", a4, p)])
    named = lambda r: sorted(set((s, v) for s, v, _ in r["refused_by_name"]))
    ok4 = (full["verdict"]["verdict"] == GL.ALLOW and full["verdict"]["cite"] == "RS" and miss["verdict"]["verdict"] == GL.REFUSE and named(miss) == [(STAMP_MISSING, "V-WORKFORCE")]
           and stale["verdict"]["verdict"] == GL.REFUSE and named(stale) == [(STAMP_STALE, "V-EXECUTIVES")] and later["verdict"]["verdict"] == GL.REFUSE and named(later) == [(STAMP_LATER, "V-EXECUTIVES")]
           and twice["verdict"]["verdict"] == GL.REFUSE and named(twice) == [(STAMP_TWICE, "V-EXECUTIVES")])
    res.append(("A2(iv)", ok4, "RS requires {V-EXECUTIVES, V-WORKFORCE}: both stamps ALLOW (%s); V-WORKFORCE's missing REFUSED %s; V2's hash stale REFUSED %s; a stamp from a later line REFUSED %s; two stamps of one view REFUSED %s" % (full["verdict"]["cite"], named(miss), named(stale), named(later), named(twice))))
    # (v) lifecycle 10
    runs = lifecycle_runs()
    rows_ = lifecycle_rows()
    agree = [(s, verdict_word(rows_[s]["verdict"]), r["verdict"]["verdict"]) for s, _, r in runs]
    ok5 = all(a == b for _, a, b in agree) and [s for s, _, _ in runs] == [7, 8, 9, 10]
    s8 = runs[1][2]
    ok5 = ok5 and [f[0] for f in s8["findings"]] == [STAMP_STALE] and runs[3][2]["verdict"]["cite"] == GL.LAW_DEFAULT and len(runs[3][2]["stamps"]) == 3 and len(runs[0][2]["stamps"]) == 2
    res.append(("A2(v)", ok5, "lifecycle 10 steps 7 to 10 decided by the loop with the stamps: %s; step 8's stale stamp is a finding and the act stands; step 10 refused with three stamps" % agree))
    # (vi) twice, and the sources
    t1 = stamps_text()
    clear_caches()
    t2 = stamps_text()
    tree = ast.parse(here_src)
    wr = set()
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        for c in ast.walk(fn):
            if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "open" and len(c.args) > 1 and isinstance(c.args[1], ast.Constant) and "w" in str(c.args[1].value):
                wr.add(fn.name)
    res.append(("A2(vi)", t1 == t2 and wr <= {"main", "planted"}, "two runs byte-equal (%d bytes); the module writes a file only in main and in the plant copy: %s; the checks module, the loop and the reader are loaded by path and run, never edited" % (len(t1), sorted(wr))))
    cp = no_check_copy(here_src)
    res.append(("A2(ii)b", not cp, "the stamper holds no copy of a check; it calls %s; findings: %s" % (", ".join(sorted(set(n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "run_checks"))), cp or "none")))
    return res + check_r2()


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

def planted(old, new, workdir):
    """A copy of this module with ONE literal line replaced (exactly once), loaded as its own module."""
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(old) == 1, "the plant site %r is found %d times" % (old, src.count(old))
    src = src.replace(old, new)
    anchor = "REPO = os.path.dirname(" + "os.path.dirname(HERE))"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "REPO = %r" % REPO)
    path = os.path.join(workdir, "stamp_planted.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)
    spec = importlib.util.spec_from_file_location("tools.constitution.stamp_planted_%d" % abs(hash(old)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def plants():
    """-> [(name, red, text)]; each plant is made on a copy and the unplanted control is green."""
    out = []
    site1 = "for p in world.links.get(v, ()):  # PLANT-1-" + "SITE"
    site3 = "stale = got[0][\"hash\"] != now  # PLANT-3-" + "SITE"
    with tempfile.TemporaryDirectory() as wd:
        control = [c for c in check_all() if c[0] in ("A2(i)", "A2(iv)", "A2(ii)b", "R2-A2(i)", "R2-A2(iii)", "R2-A2(iv)")]
        out.append(("control", all(ok for _, ok, _ in control), "the unplanted module: A2(i), A2(iv), A2(ii)b, R2-A2(i), R2-A2(iii) and R2-A2(iv) %s" % ("green" if all(ok for _, ok, _ in control) else "RED")))
        m1 = planted(site1, "for p in world.links.get(v, ())[:0]:  # planted: no parent is climbed", wd)
        w = m1.scratch_world()
        r = m1.process(w, m1.make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS"))
        want = set(["V-EXECUTIVES", "V-WORKFORCE"]) - set(r["climb"])
        named = [(s, v) for s, v, _ in r["refused_by_name"]]
        miss = [(s, v) for s, v, _ in r["findings"]]
        red = bool(want) and (STAMP_MISSING, "V-WORKFORCE") in miss and r["verdict"]["verdict"] == GL.REFUSE and (STAMP_MISSING, "V-WORKFORCE") in named
        out.append(("PLANT 1 one parent dropped from the climb", red, "climb %s; the stamp of %s is missing, named as a finding %s; the act's required stamps then refused by name %s" % (r["climb"], sorted(want), miss, named)))
        copy_src = open(os.path.abspath(__file__), encoding="utf-8").read() + "\n\ndef c2_operation_declared(ops_list, action):\n    W = _load('awigos_cc8_words', 'tools/constitution/" + "words.py')\n    return W.dot(action, tuple(ops_list))\n"
        found = no_check_copy(copy_src)
        out.append(("PLANT 2 a copy of a check written inside the stamper", bool(found), "refused by name: %s" % (found or "NOT FOUND")))
        m3 = planted(site3, "stale = False  # planted: the hash comparison removed", wd)
        w3 = m3.scratch_world()
        a = m3.make_act("eve", "publish", "handbook", view="V-EXECUTIVES", cite="RS")
        q = w3.position_of(GL.RETIRE, "R4") - 1
        r3 = m3.process(w3, a, carried=[m3.stamp_view(w3, "V-EXECUTIVES", a, q), m3.stamp_view(w3, "V-WORKFORCE", a, w3.next_position())])
        out.append(("PLANT 3 the hash comparison removed", r3["verdict"]["verdict"] == GL.ALLOW, "a stale stamp of V-EXECUTIVES (read at line %d) is accepted: the act is %s citing %s, where the control REFUSES it by name" % (q, r3["verdict"]["verdict"], r3["verdict"]["cite"])))
        out += plants_r2(wd)
    return out


def plants_r2(wd):
    """RE-CUT 2's three plants, each made on a copy; red = the defect is named."""
    out = []
    site1 = "return FLOOR_STEPS, []  # PLANT-R2-1-" + "SITE"
    site3 = "s[\"kept\"], s[\"kept_why\"] = kept, kept_why  # PLANT-R2-3-" + "SITE"
    m1 = planted(site1, "return CEILING_STEPS, []  # planted: the floor read as the ceiling", wd)
    w1 = m1.scratch_world(m1.DEEP)
    at = m1.duty_marks(w1)["floor"]
    a1 = m1.make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=at)
    r1 = m1.process(w1, a1)
    beyond = [(f, v) for f, v, _ in r1["findings"] if f == m1.STAMP_BEYOND]
    out.append(("R2-PLANT 1 the floor read as the ceiling (every parent stamped with no duty row)", bool(beyond) and r1["stamped"] != ["V-EXECUTIVES"],
                "with no duty row in force the act is stamped by %s; named: %s" % (r1["stamped"], beyond or "NOT NAMED")))
    wv = scratch_world(BASE_LINKS, "as-views")
    try:
        process(wv, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=duty_marks(wv)["depth-1"]))
        named, why = None, "NOT REFUSED"
    except StampRefused as e:
        named, why = e.name, e.reason
    ctl = scratch_world(BASE_LINKS)
    process(ctl, make_act("eve", "edit", "policy-document", view="V-EXECUTIVES", cite="R2", at=duty_marks(ctl)["depth-1"]))        # the control row is accepted
    out.append(("R2-PLANT 2 the depth read as a list of view ids (a duty row whose class holds a view id)", named == DEPTH_AS_VIEWS, "refused by name %s: %s" % (named, why)))
    m3 = planted(site3, "s[\"kept\"], s[\"kept_why\"] = False, \"planted: the mark dropped\"  # planted", wd)
    w3 = m3.scratch_world()
    r3 = m3.process(w3, m3.make_act("the-os", m3.GL.DECIDE, "P1", view="V-OS", at=m3.duty_marks(w3)["floor"]))
    out.append(("R2-PLANT 3 the record mark dropped", bool(r3["made"]) and all(not s_["kept"] for s_ in r3["made"]) and r3["kept"],
                "a rule's decision act, which the record level's floor keeps (the record mark reads kept), has its stamps marked NOT KEPT (the control marks them KEPT: %s)" % process(scratch_world(), make_act("the-os", GL.DECIDE, "P1", view="V-OS", at=duty_marks(scratch_world())["floor"]))["kept"]))
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the command line

def main(argv):
    args = list(argv)
    write = None
    if "--write" in args:
        i = args.index("--write")
        write = args[i + 1]
        del args[i:i + 2]
    if args == ["--check"]:
        res = check_all()
        for i, ok, text in res:
            print("%s %s: %s" % ("GREEN" if ok else "RED  ", i, text))
        return 0 if all(ok for _, ok, _ in res) else 1
    if args == ["--plants"]:
        res = plants()
        for name, red, text in res:
            print("%s %s: %s" % ("GREEN" if (red if name != "control" else red) else "RED  ", name, text))
        return 0 if all(red for _, red, _ in res) else 1
    if args == ["--depth"]:
        text, key = depth_text(), duty_key_tsv()
        if write:
            os.makedirs(write, exist_ok=True)
            with open(os.path.join(write, "STAMPS-DEPTH.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            with open(os.path.join(write, "DUTY-KEY.tsv"), "w", encoding="utf-8") as fh:
                fh.write(key)
        else:
            sys.stdout.write(text)
        return 0
    if args == ["--scratch"]:
        text = stamps_text()
        if write:
            os.makedirs(write, exist_ok=True)
            with open(os.path.join(write, "STAMPS.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            with open(os.path.join(write, "LIFECYCLE-10.tsv"), "w", encoding="utf-8") as fh:
                fh.write(lifecycle_tsv())
        else:
            sys.stdout.write(text)
        return 0
    sys.stdout.write(__doc__)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
