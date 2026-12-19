#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library store that reads the vocabulary world of tools/foundation/vocab_world.py,
# its birth lines and nesting-link lines, and writes every term's region on each axis as rows in the same written form: one region row that births the region, then one member row for each term the region holds;
# it then reads the rows back by the region's id, answers 'no such region' for a region no row declares, and ties its one walk of the closure to word 13 of the calculus; it opens no file of the record, builds no chain,
# signs nothing and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""region_store.py - THE REGION STORE, FIRST OVER THE VOCABULARY WORLD (AWIG-VE1; re-pinned by AWIG-CC2G and AWIG-CC2K to the ledger v0.20 and the nesting table v0.5): every term's region on each axis as rows, read back by id.

    python3 tools/foundation/region_store.py [--ledger PATH] [--nesting PATH] [--delta PATH]... [--figures PATH] [--write-lines PATH] [--write-store PATH]     the checks, printed
    python3 tools/foundation/region_store.py --plants [same paths]                                                                                  the three plants, each made on a copy and each red
    python3 tools/foundation/region_store.py --ask ID_OR_TERM:AXIS [same paths]                                                                      one region read back (z.<id>, or W10:STANDS-ON)
    python3 tools/constitution/region_store.py --walk-check [RECORDS [SEED]]                                                                          the check mode over random small records, the count printed

THE WORLD. The first rows are the vocabulary world exactly as tools/foundation/vocab_world.py builds it (three seeds, one birth per term, the nesting-link rows): the store never edits them, and the
check (v) reads them back byte-equal. After them come two birth rows for the two acts the store adds ('region' and 'holds'), then the region rows.

THE REGIONS. A link row says: the child is nested in the parent (the word is EM, a core child lying wholly inside the parent, or NS, an edge child on the parent's edge, C18: a nesting link has these two words; the table v0.5 holds one NS row, W05 bound in W06 line). The store reads a link of either word as the child nested in the parent, and the word of a link makes no difference to a region. So the region of a term on an axis holds the term and every term nested in it by
those links, followed down through any number of links (the term itself is a member: a region holds itself, nested word ONE). On the STANDS-ON axis the region of W02 therefore holds every term that
stands on W02. A region EXISTS for a term on an axis when a link row of that axis names the term, as child or as parent; a term no link of the axis names has NO region on it, and 'no rows, no region'
(design/80 B1) answers 'no such region'. A declared region (it is declared by the relationship rows, not a box of classes) is written as:
    one REGION row   actor creator, action region carrying the axis as its one detail, object the region (a new name RGN.<AXIS>.<term id>), target the term whose region it is;
    then one HOLDS row per member, in the order of the ledger   actor creator, action holds carrying the axis, object the member term, target the region.
A region is read back by its id (z. and the base62 birth number of its region row), or by its term and its axis. The members are written once, in the order the ledger gives its terms, so two builds are byte-equal.

THE ONE WALK (AWIG-SW6E PART M3, design/88 [L2], [L3], [L4]). The WRITER finds a region's members by chain_reach, the ONE walk of this module (the view of word 13's Nested: the link rows read downward from the term, transitive, a ring does not loop);
every other tool that needs what a thing's chain reaches calls it. The second definition (a fixed point over bit sets) is gone: in check mode the walk is asked of words.world the same questions and the answers are compared (check (vi)). The cycles of layer 2
(design/79 section 2: its laws cite one another in any order) make the terms of one cycle hold one another: their regions are the same set. Word 13 refuses a link set that places a thing in itself, so a question over a ring is counted as refused and is not compared.

THE CHECKS (each can fail; the plants prove it):
  (i)   every term's region on each axis it is named on is rows in the store, read back by its id and by its term and axis, its members equal to the closure the walk gives;
  (ii)  no rows, no region: every term and axis no link names answers 'no such region', an id never born answers it, the id of a term answers it, and the store holds no region (and no member row of one) that
        the links do not declare;
  (iii) the closure: W01's region holds every term, and the closure of the nine named words (W01 W02 W03 W04 W05 W06 W07 W08 W10) equals the walk's closure and, when a figures file is given, the figures in it;
  (iv)  two builds byte-equal;
  (v)   the vocabulary world is the first rows of the store, byte-equal to the lines tools/foundation/vocab_world.py builds from the same inputs;
  (vi)  the one walk is tied to word 13: the closures that the checks take are asked of words.world (a sample of the distinct questions), and the count is printed, none is red.
Exit 0 when every check holds; 1 when one fails (listed, never fixed here); 2 when it cannot run; 3 on bad arguments.
"""
import sys

sys.dont_write_bytecode = True

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
METHOD = os.path.join(REPO, "planning", "method")
DEFAULT_NESTING = os.path.join(METHOD, "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
DEFAULT_LEDGER = os.path.join(METHOD, "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import vocab_world as vw
from . import births as BR          # NOTE[SW6E-M1B] the place of a birth row is the births module's (design/88 [L2], [L4])
line_form = vw.line_form

REGION = "region"
HOLDS = "holds"
ACTS = (REGION, HOLDS)
NAME_FAMILY = "RGN"
AXES = vw.AXES
CREATOR = vw.CREATOR
CREATE = vw.CREATE
TIME = vw.TIME
ROOT = vw.ROOT
NO_SUCH_REGION = "no such region"
FOUND = "region"
NINE = ("W01", "W02", "W03", "W04", "W05", "W06", "W07", "W08", "W10")

UNKNOWN_AXIS = "unknown-axis"
REGION_NOT_WRITABLE = "region-not-writable"
DUPLICATE_TERM = vw.DUPLICATE_TERM


class GrowRefused(ValueError):
    """NOTE[SW6E-PD-1] a record that cannot take the rows laid at its end as a growth: .name says why, and the caller builds the record whole from the lines (never a second answer from a half-grown one)."""

    def __init__(self, name, reason):
        ValueError.__init__(self, "GROW REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason


class RegionRefused(ValueError):
    """A refusal; .name is one of the names above; .listing holds what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


# ---------------------------------------------------------------------------------------------------------------------------------- reading

def read_terms(ledger_path, delta_paths=()):
    """[(id, term word, layer, built_from text)] the ledger's rows in file order, then each delta's rows in file order. A repeated id is refused by name."""
    out = []
    seen = set()
    for path in (ledger_path,) + tuple(delta_paths):
        _, rows, _ = vw._read(path)
        for r in rows:
            i = r["id"]
            if i in seen:
                raise RegionRefused(DUPLICATE_TERM, "the id %s is a row of two files or twice in one" % i, [i])
            seen.add(i)
            out.append((i, r["term"], r["layer"], r["built_from"]))
    return out


def read_figures(path):
    """{id: size} from a text file of lines 'ID TAB size'; a line that starts with # and the header line are skipped."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh.read().split("\n"):
            if not line.strip() or line.startswith("#") or line.startswith("id\t"):
                continue
            cells = line.split("\t")
            out[cells[0]] = int(cells[1])
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the one walk (AWIG-SW6E PART M3; design/88 [L2], [L3], [L4], B2)
# NOTE[SW6E-PM3] WHAT A THING'S CHAIN REACHES IS ONE VIEW of word 13's Nested (W13: nesting is transitive; a link places a thing in its container; a closure that places a thing in itself is refused at the write). It stands HERE, in this one module, and every tool calls it:
# the loop's chain, the loop's placed-in, the store's closure, the reader's union of views, the generator's things under a world. No second code of it stands in any of them. The view is the closure of the step a caller gives it: `step(y)` answers the things y lies directly in
# (`down` False, the chain of a thing upward) or the things that lie directly in y (`down` True, the region of a term downward); the view answers the things reached from `starts`, the starts included, each thing once, a ring met as a thing already reached (cycle-safe).
# IN CHECK MODE (AWIG_TIE_CHECK=1, or tie_on()) every question put to the view is asked of words.world too, and the two answers are compared: the steps the walk took become link things (a member, a container, the name 'in'), and for each thing of the walk's graph the formula's Nested says
# whether the thing is reached. ONE difference stops the run by name (WalkTieBroken, W13). The formula refuses a ring (a link set that places a thing in itself): such a question is counted apart as REFUSED and is not compared, and a check mode that asked no question is red
# (the count is printed by tie_report(); design/88 I3). A question already asked of the formula (the same starts and the same steps) is not asked again.
TIE_ENV = "AWIG_TIE_CHECK"
WALK_VIEW = "chain_reach"
ASK_LIMIT = 64          # a walk whose graph holds more things than this is put to the formula only by the sample of tie_on(every=...); the formula costs about 0.03 s for each thing asked
CHECK = None          # the check mode's counts, or None when it is off: {"put": questions put to the view, "asked": distinct questions asked of the formula, "calls": words.world calls, "refused": questions the formula refuses (a ring), "selfsteps": steps from a thing to itself left out of the questions, "large": not asked (too large), "sampled": distinct questions left out by the sample, "broken": differences}
_ASKED, _EVERY, _LIMIT = set(), 1, ASK_LIMIT


class _Ring(Exception):
    """word 13 refused the steps of a walk: they place a thing in itself."""


class WalkTieBroken(AssertionError):
    """NOTE[SW6E-PM3] the view's answer and word 13's differ: .name is the word (W13), .listing the case (the starts, the steps taken, the two answers)."""

    def __init__(self, name, reason, listing=None):
        AssertionError.__init__(self, "TIE BROKEN %s: %s" % (name, reason))
        self.name, self.reason, self.listing = name, reason, listing


def tie_on(every=1, limit=ASK_LIMIT):
    """The check mode on, its counts at zero; every = ask each every-th distinct question (1: all); limit = the most things in a graph asked of the formula whole. -> the counts."""
    global CHECK, _ASKED, _EVERY, _LIMIT
    CHECK = {"put": 0, "asked": 0, "calls": 0, "refused": 0, "selfsteps": 0, "large": 0, "sampled": 0, "broken": 0}
    _ASKED, _EVERY, _LIMIT = set(), max(1, int(every)), limit
    return CHECK


def tie_off():
    """The check mode off; -> the counts it kept (None when it was off)."""
    global CHECK
    got, CHECK = CHECK, None
    return got


def tie_report():
    """The one report line of the check mode; None when it is off. A caller prints it when its run ends (zero questions is red, design/88 I3)."""
    if CHECK is None:
        return None
    return "TIE W13 (region_store.chain_reach, words.world): %d questions put to the view, %d asked of the formula (%d world calls; %d compared, %d refused by the formula as a ring), %d steps from a thing to itself left out of the questions, %d too large to ask, %d left out by the sample, %d differences" % (
        CHECK["put"], CHECK["asked"], CHECK["calls"], CHECK["asked"] - CHECK["refused"], CHECK["refused"], CHECK["selfsteps"], CHECK["large"], CHECK["sampled"], CHECK["broken"])


def chain_reach(starts, step, down=False, via=None):
    """THE ONE WALK (the view of word 13's Nested): the things reached from `starts` by `step`, the starts included, each once. step(y) = the things y lies directly in (down False) or the things that lie directly in y (down True). Transitive; a ring does not loop.
    via, when a dict is given, is filled with {thing: the thing that first reached it} for the things the walk reached beyond the starts. Tied to words.world in check mode."""
    reach, todo = set(starts), list(starts)
    taken = None if CHECK is None else []
    while todo:
        y = todo.pop()
        out = step(y)
        if taken is not None:
            out = list(out)
            taken.append((y, out))
        for t in out:
            if t not in reach:
                reach.add(t)
                todo.append(t)
                if via is not None:
                    via[t] = y
    if taken is not None:
        _tie_walk(starts, taken, reach, down)
    return reach


def reach_path(via, thing):
    """The way the walk reached a thing: [thing, the thing that first reached it, the thing that first reached that, ...] up to a start, read from the `via` that chain_reach filled. A start (no entry) is a path of itself."""
    path = [thing]
    for _ in range(len(via) + 1):
        if path[-1] not in via:
            break
        path.append(via[path[-1]])
    return path


def _tie_walk(starts, taken, reach, down):
    """The question put to words.world for one walk taken; one difference stops by name."""
    CHECK["put"] += 1
    if set(y for y, _ in taken) != reach:
        CHECK["broken"] += 1
        raise WalkTieBroken("W13", "the view reached things it took no step from: nesting is transitive, so every thing reached is stepped from", [sorted(map(str, starts)), sorted(map(str, reach))])
    edges = sorted(set((str(y), str(t)) for y, out in taken for t in out))
    own = [e for e in edges if e[0] == e[1]]          # a step from a thing to itself (a set that lists itself, a region that holds itself): the walk reads it as a thing already reached, the starts being included; the formula refuses a link that places a thing in itself, so the question is put without it and the steps are counted
    edges = [e for e in edges if e[0] != e[1]]
    CHECK["selfsteps"] += len(own)
    nodes = sorted(set(str(s) for s in starts) | set(x for e in edges for x in e))
    key = (down, tuple(sorted(str(s) for s in starts)), tuple(edges))
    if key in _ASKED:
        return
    _ASKED.add(key)
    if (len(_ASKED) - 1) % _EVERY:
        CHECK["sampled"] += 1
        return
    if len(nodes) > _LIMIT:          # the formula costs about the things of the graph times its steps: a graph over the limit is counted and not asked (tie_on(limit=...) asks it)
        CHECK["large"] += 1
        return
    CHECK["asked"] += 1
    from . import words as calculus
    prefix = "link:"
    while any(n.startswith(prefix) for n in nodes):
        prefix = "~" + prefix
    lids = tuple("%s%d" % (prefix, i) for i in range(len(edges)))
    ids = tuple(nodes) + lids
    ref = calculus.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=(0, 1), universe=ids)
    present = {0: 1, 1: 1}
    links = []
    for lid, (y, t) in zip(lids, edges):
        member, container = (t, y) if down else (y, t)          # a step up says y lies in t; a step down says t lies in y
        links.append(calculus.entity(ref, lid, {"member": ids, "container": ids, "name": ("in",)},
                                     {"E": present, "member": {0: member, 1: member}, "container": {0: container, 1: container}, "name": {0: "in", 1: "in"}}))

    def inside(c):
        CHECK["calls"] += 1
        e = calculus.entity(ref, c, {}, {"E": present})
        try:
            return set(calculus.world(ref, e, [], 0, links=links)["Nested"]) - set(lids)
        except ValueError as exc:
            if "inside itself" not in str(exc):
                raise
            raise _Ring()
    want = set(str(s) for s in starts)
    try:
        if down:
            for s in sorted(want):
                want |= inside(s)
        else:
            inner = dict((c, inside(c)) for c in nodes)
            want |= set(c for c in nodes if any(s in inner[c] for s in want))
    except _Ring:          # the formula refuses a link set that places a thing in itself (a self-link, a ring): its domain is the rings-free sets
        CHECK["refused"] += 1
        return
    got = set(str(x) for x in reach)
    if got != want:
        CHECK["broken"] += 1
        raise WalkTieBroken("W13", "the view reaches %s from %s and word 13 (words.world) reaches %s over the steps %s" % (sorted(got), sorted(map(str, starts)), sorted(want), edges), [sorted(map(str, starts)), edges, sorted(got), sorted(want)])


if os.environ.get(TIE_ENV):
    tie_on()          # the environment word turns the check mode on at import; the caller prints tie_report() when its run ends


# ---------------------------------------------------------------------------------------------------------------------------------- the regions

def region_name(axis, term_id):
    return "%s.%s.%s" % (NAME_FAMILY, axis, term_id)


def declared_regions(terms, links):
    """[(axis, term id)]: a region for every term some link of the axis names, as child or as parent; the axes in order, the terms in the ledger's order. A link of another axis is refused by name."""
    named = dict((ax, set()) for ax in AXES)
    for r in links:
        if r["axis"] not in named:
            raise RegionRefused(UNKNOWN_AXIS, "a link row has the axis %r" % (r["axis"],), [r["axis"]])
        named[r["axis"]].add(r["child"])
        named[r["axis"]].add(r["parent"])
    return [(ax, t[0]) for ax in AXES for t in terms if t[0] in named[ax]]


def _order(terms):
    return dict((t[0], k) for k, t in enumerate(terms))


def closure_by_walk(terms, links, axis):
    """{term id: [member ids in the ledger's order]}, for every term a link of the axis names. Members: the term, then every child of it, and every child of those, by the links of the axis: the closure is the one walk's (chain_reach, downward)."""
    order = _order(terms)
    kids = {}
    named = []
    for r in links:
        if r["axis"] != axis:
            continue
        if r["child"] not in order or r["parent"] not in order:
            raise RegionRefused(REGION_NOT_WRITABLE, "the link %s > %s names a term no row of the ledger births" % (r["child"], r["parent"]), [r["child"], r["parent"]])
        kids.setdefault(r["parent"], []).append(r["child"])
        named += [r["child"], r["parent"]]
    out = {}
    for t in sorted(set(named), key=order.__getitem__):
        out[t] = sorted(chain_reach([t], lambda x: kids.get(x, ()), down=True), key=order.__getitem__)          # NOTE[SW6E-M3] the one walk, called: the term and every term nested in it by the links of the axis
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the rows

def store_rows(terms, nest):
    """[dict] the rows of the store in order: the vocabulary world's rows (vocab_world.world_rows, unedited), the births of the two acts, then for each declared region its region row and its member rows."""
    rows = list(vw.world_rows(terms, nest))
    links = vw.all_links(terms, nest)
    rows += [{"actor": CREATOR, "action": CREATE, "object": a} for a in ACTS]
    walks = dict((ax, closure_by_walk(terms, links, ax)) for ax in AXES)
    for ax, tid in declared_regions(terms, links):
        name = region_name(ax, tid)
        rows.append({"actor": CREATOR, "action": line_form.Detailed(REGION, ax), "object": name, "target": tid})
        for m in walks[ax][tid]:
            rows.append({"actor": CREATOR, "action": line_form.Detailed(HOLDS, ax), "object": m, "target": name})
    return rows


def encode(rows):
    """-> (table, lines). One text line (with its new line) per row; the form's refusals pass through."""
    table = line_form.names_to_ids(rows)
    table.require_all_born()
    return table, [line_form.encode_row(r, table, [TIME, TIME, TIME]) for r in rows]


def build(terms, nest):
    """-> (rows, table, lines)."""
    rows = store_rows(terms, nest)
    table, lines = encode(rows)
    return rows, table, lines


# ---------------------------------------------------------------------------------------------------------------------------------- reading a store back

class Store(object):
    """The regions read back from the lines. regions: {region id text: {id, name, axis, term, members, line, member_lines}} in row order; strays: member rows whose region no region row births (or whose axis differs from its region's).
    members keeps its shape, the member names in row order; BESIDE it, line is the line position of the region row and member_lines the line position of each member's holds row, in the order of members (a line's position is its place in
    the lines from line_form.FIRST_POSITION, as the record numbers it): what a reading at a line reads (the ruling of 13 Nov on membership, M2). A stray keeps no line."""

    def __init__(self, lines, table):
        self.table = table
        self.regions = {}
        self.strays = []
        self.by_name = {}          # NOTE[SW6E-PD-1] region name -> region id, kept so that rows laid at the end read on (the same dictionary the whole read fills)
        self.read(lines, line_form.FIRST_POSITION)

    def read(self, lines, first, fresh=None):
        """NOTE[SW6E-PD-1] THE ONE READING OF THE LINES, for the whole read (fresh None) and for the rows laid at the end (grown): -> [(kind, region id, member, line position)], one event for each region row ('region') and each holds row that a region takes ('holds'), in line order.
        With `fresh` (the ids of the regions this store has copied for itself) a region that a row touches is copied first, so that the store this one grew from is never changed; a region row that names a region already born is refused by name (a whole read replaces it)."""
        events = []
        for pos, ln in enumerate(lines, first):
            row, _, _ = line_form.decode_line(ln, self.table)
            act = row["action"]
            if not isinstance(act, line_form.Detailed):
                continue
            if act.value == REGION:
                rid = self.table.id_of(row["object"])
                if fresh is not None:
                    if rid in self.regions:
                        raise GrowRefused("region-born-twice", "the region row at line %d names the region %s that a row before it births: a whole read replaces it, a growth does not" % (pos, row["object"]))
                    fresh.add(rid)
                self.regions[rid] = {"id": rid, "name": row["object"], "axis": act.extra, "term": row["target"], "members": [], "line": pos, "member_lines": []}
                self.by_name[row["object"]] = rid
                events.append(("region", rid, None, pos))
            elif act.value == HOLDS:
                rid = self.by_name.get(row["target"])
                if rid is None or self.regions[rid]["axis"] != act.extra:
                    self.strays.append((row["object"], row["target"], act.extra))
                else:
                    rec = self.regions[rid]
                    if fresh is not None and rid not in fresh:
                        rec = self.regions[rid] = dict(rec, members=list(rec["members"]), member_lines=list(rec["member_lines"]))
                        fresh.add(rid)
                    rec["members"].append(row["object"])
                    rec["member_lines"].append(pos)
                    events.append(("holds", rid, row["object"], pos))
        return events

    def grown(self, lines, table, first):
        """NOTE[SW6E-PD-1] -> (the store that reads `lines` at the end of this one's, [events]): this store is not changed; the regions that a new row touches are copied, the others are shared. `first` = the line position of the first new row."""
        new = object.__new__(Store)
        new.table = table
        new.regions = dict(self.regions)
        new.strays = list(self.strays)
        new.by_name = dict(self.by_name)
        events = new.read(lines, first, set())
        return new, events

    def ask(self, region_id):
        """One region by its id. A region no row declares: found False, answer 'no such region'."""
        rec = self.regions.get(region_id)
        if rec is None:
            return {"found": False, "answer": NO_SUCH_REGION, "id": region_id}
        return {"found": True, "answer": FOUND, "id": rec["id"], "axis": rec["axis"], "term": rec["term"], "members": list(rec["members"])}

    def id_of(self, term_id, axis):
        """The id of the region of a term on an axis, or None when no row births it."""
        pos = self.table.births.get(region_name(axis, term_id))
        return None if pos is None else line_form.id_text(BR.position(pos - 1))          # NOTE[SW6E-M1B] a region's id is the written form of the place of its birth row (the births module's position of that row's index)

    def ask_term(self, term_id, axis):
        rid = self.id_of(term_id, axis)
        if rid is None:
            return {"found": False, "answer": NO_SUCH_REGION, "id": None, "term": term_id, "axis": axis}
        return self.ask(rid)


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

def _sample(items, n=8):
    items = list(items)
    return ", ".join(str(x) for x in items[:n]) + (" ... (%d in all)" % len(items) if len(items) > n else "")


CHECK_EVERY = 6          # the checks put every sixth distinct question to words.world: the formula costs about a second for a closure of the vocabulary's size, and the checks run several times (the plants)


def _tied_closures(terms, links):
    """-> ({axis: {term: members}}, counts): the closure of each axis by the one walk, taken in check mode (a sample of the distinct questions asked of words.world); a caller's own check mode is kept and put back. A difference is a count and a name, never a crash: the closure is then taken again untied."""
    global CHECK, _ASKED, _EVERY, _LIMIT
    kept = (CHECK, _ASKED, _EVERY, _LIMIT)
    counts = tie_on(every=CHECK_EVERY)
    try:
        try:
            closures = dict((ax, closure_by_walk(terms, links, ax)) for ax in AXES)
        except WalkTieBroken as e:
            counts["stopped"] = str(e)
            CHECK = None
            closures = dict((ax, closure_by_walk(terms, links, ax)) for ax in AXES)
        return closures, dict(counts)
    finally:
        CHECK, _ASKED, _EVERY, _LIMIT = kept


def run_checks(terms, nest, rows=None, figures=None):
    """-> (ok, report lines). The checks on the given inputs. rows: the store's rows when a caller crafts them (a plant); else the store is built from the inputs. A refusal while building is a failed check named in the report."""
    rep = []
    ok = True

    def verdict(label, good, detail):
        nonlocal ok
        rep.append("%s %s: %s" % (label, "yes" if good else "NO", detail))
        if not good:
            ok = False

    try:
        links = vw.all_links(terms, nest)
        if rows is None:
            rows = store_rows(terms, nest)
        table, lines = encode(rows)
        store = Store(lines, table)
        declared = declared_regions(terms, links)
        second, tie = _tied_closures(terms, links)
    except (vw.VocabRefused, line_form.LineFormRefused, RegionRefused) as e:
        rep.append("BUILD REFUSED %s: %s" % (e.name, e.reason))
        for x in e.listing:
            rep.append("  " + str(x))
        return False, rep
    ids = [t[0] for t in terms]
    dec = set(declared)

    # (i) every region as rows, read back by id and by term and axis
    missing, wrong = [], []
    for ax, tid in declared:
        a = store.ask_term(tid, ax)
        if not a["found"]:
            missing.append("%s %s" % (ax, tid))
            continue
        by_id = store.ask(a["id"])
        if by_id != a or a["axis"] != ax or a["term"] != tid:
            wrong.append("%s %s read back by id differs from read back by term" % (ax, tid))
            continue
        want = second[ax][tid]
        if a["members"] != want:
            lost = [m for m in want if m not in a["members"]]
            extra = [m for m in a["members"] if m not in want]
            wrong.append("%s %s: %d members, the walk's closure %d; missing %s; extra %s" % (ax, tid, len(a["members"]), len(want), _sample(lost) or "none", _sample(extra) or "none"))
    n_by_axis = dict((ax, sum(1 for a, _ in declared if a == ax)) for ax in AXES)
    detail = "%d regions declared (%s), %d read back with their members equal to the walk's closure" % (
        len(declared), ", ".join("%s %d" % (ax, n_by_axis[ax]) for ax in AXES), len(declared) - len(missing) - len(wrong))
    if missing:
        detail += "; declared by a link and no rows: " + _sample(missing)
    if wrong:
        detail += "; wrong: " + " | ".join(wrong[:4]) + (" ... (%d wrong in all)" % len(wrong) if len(wrong) > 4 else "")
    verdict("(i) every region as rows, each read back by its id and by its term and axis", not missing and not wrong, detail)

    # (ii) no rows, no region
    undeclared = [(ax, t) for ax in AXES for t in ids if (ax, t) not in dec]
    answered = [(ax, t) for ax, t in undeclared if store.ask_term(t, ax)["answer"] == NO_SUCH_REGION]
    never = store.ask("z.ZZZZZZ")["answer"] == NO_SUCH_REGION
    a_term = store.ask(line_form.id_text(table.births[ids[0]]))["answer"] == NO_SUCH_REGION
    unasked = [(rec["axis"], rec["term"]) for rec in store.regions.values() if (rec["axis"], rec["term"]) not in dec]
    unasked_names = ["%s %s" % x for x in unasked]
    good = len(answered) == len(undeclared) and never and a_term and not unasked and not store.strays
    detail = "%d term-and-axis pairs no link names, %d answer '%s'; an id never born answers it: %s; the id of a term answers it: %s; regions held unasked: %d%s; member rows with no region: %d" % (
        len(undeclared), len(answered), NO_SUCH_REGION, "yes" if never else "NO", "yes" if a_term else "NO", len(unasked), (" (" + _sample(unasked_names) + ")") if unasked else "", len(store.strays))
    verdict("(ii) no rows, no region", good, detail)

    # (iii) the closure
    root = store.ask_term(ROOT, vw.STANDS_ON)
    holds_all = root["found"] and root["members"] == ids
    counts = []
    off = []
    for w in [w for w in NINE if w in set(ids)]:
        a = store.ask_term(w, vw.STANDS_ON)
        n = len(a["members"]) if a["found"] else 0
        counts.append((w, n))
        if not a["found"] or n != len(second[vw.STANDS_ON][w]):
            off.append("%s read back %d, the walk's closure %d" % (w, n, len(second[vw.STANDS_ON][w])))
        if figures is not None and figures.get(w) != n:
            off.append("%s read back %d, the figure %s" % (w, n, figures.get(w)))
    verdict("(iii) the closure: W01's region holds every term; the nine words equal the walk's closure%s" % (" and the figures" if figures is not None else ""),
            holds_all and not off, "W01's region holds %d of %d terms; %s%s" % (len(root["members"]) if root["found"] else 0, len(ids), " ".join("%s %d" % c for c in counts), ("; " + " | ".join(off)) if off else ""))

    # (iv) two builds byte-equal
    first = build(terms, nest)[2]
    again = build(terms, nest)[2]
    verdict("(iv) two builds byte-equal", first == again, "%d lines, %d bytes" % (len(first), sum(len(ln) for ln in first)))

    # (v) the vocabulary world is the first rows
    world = vw.build(terms, nest)[2]
    verdict("(v) the vocabulary world is the first rows of the store, byte-equal", lines[:len(world)] == world, "%d lines" % len(world))

    # (vi) the one walk is tied to word 13
    verdict("(vi) the one walk is tied to word 13 (words.world)", tie["asked"] > 0 and not tie["broken"] and not tie.get("stopped"),
            "%d closures put to the walk, %d distinct questions asked of the formula (%d world calls), %d refused by the formula (a ring), %d left out by the sample, %d differences%s" % (
                tie["put"], tie["asked"], tie["calls"], tie["refused"], tie["sampled"], tie["broken"], ("; " + tie["stopped"]) if tie.get("stopped") else ""))

    n_hold = sum(len(r["members"]) for r in store.regions.values())
    rep.append("COUNTS terms %d, regions %d (STANDS-ON %d, TIER %d), member rows %d, store lines %d, world lines %d, acts added %d" % (
        len(ids), len(store.regions), n_by_axis[vw.STANDS_ON], n_by_axis[vw.TIER], n_hold, len(lines), len(world), len(ACTS)))
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

def _drop_region(rows, axis, term_id):
    """A copy of the rows without the region row of a term on an axis and without its member rows."""
    name = region_name(axis, term_id)
    return [r for r in rows if r.get("object") != name and not (r.get("target") == name and isinstance(r["action"], line_form.Detailed) and r["action"].value == HOLDS)]


def _drop_member(rows, axis, term_id, member):
    """A copy of the rows without the one member row of `member` in the region of a term on an axis."""
    name = region_name(axis, term_id)
    return [r for r in rows if not (r.get("target") == name and r.get("object") == member and isinstance(r["action"], line_form.Detailed) and r["action"].value == HOLDS)]


def _plant_unasked(terms, nest, rows):
    """PLANT 1: a region no link declares (the first term-and-axis pair no link names), with its one member row, added to a copy of the rows."""
    links = vw.all_links(terms, nest)
    dec = set(declared_regions(terms, links))
    ax, tid = [(a, t[0]) for a in AXES for t in terms if (a, t[0]) not in dec][0]
    name = region_name(ax, tid)
    return rows + [{"actor": CREATOR, "action": line_form.Detailed(REGION, ax), "object": name, "target": tid},
                   {"actor": CREATOR, "action": line_form.Detailed(HOLDS, ax), "object": tid, "target": name}], (ax, tid)


def run_plants(terms, nest, figures=None, term="W10"):
    """-> (ok, report lines). The real inputs are green first; each plant must be red by its own check, else the run fails. `term` is the term whose STANDS-ON region plants 2 and 3 are made on (W10 for the pinned inputs)."""
    rep = []
    green, _ = run_checks(terms, nest, figures=figures)
    rep.append("REAL INPUTS: %s" % ("green" if green else "RED"))
    ok = green
    base = store_rows(terms, nest)

    p1, (ax1, t1) = _plant_unasked(terms, nest, base)
    clean = Store(*reversed(encode(base)))
    asked = clean.ask_term(t1, ax1)["answer"]
    red1, r1 = run_checks(terms, nest, rows=p1, figures=figures)
    named1 = [x for x in r1 if x.startswith("(ii)") and " NO:" in x and "%s %s" % (ax1, t1) in x]
    rep.append("PLANT 1 (a region of %s on %s that no link declares, held unasked; the clean store answers '%s'): %s" % (t1, ax1, asked, "red" if (not red1 and named1 and asked == NO_SUCH_REGION) else "STAYS GREEN OR WRONG RED"))
    rep += ["    " + x for x in named1]
    ok = ok and not red1 and bool(named1) and asked == NO_SUCH_REGION

    p2 = _drop_region(base, vw.STANDS_ON, term)
    red2, r2 = run_checks(terms, nest, rows=p2, figures=figures)
    named2 = [x for x in r2 if x.startswith("(i)") and " NO:" in x and "declared by a link and no rows" in x and "STANDS-ON %s" % term in x]
    rep.append("PLANT 2 (the rows of the region of %s on STANDS-ON removed): %s" % (term, "red" if (not red2 and named2) else "STAYS GREEN OR WRONG RED"))
    rep += ["    " + x for x in named2]
    ok = ok and not red2 and bool(named2)

    walk = closure_by_walk(terms, vw.all_links(terms, nest), vw.STANDS_ON)
    gone = walk[term][-1]
    p3 = _drop_member(base, vw.STANDS_ON, term, gone)
    red3, r3 = run_checks(terms, nest, rows=p3, figures=figures)
    named3 = [x for x in r3 if (x.startswith("(i)") and " NO:" in x and gone in x) or (x.startswith("(iii)") and " NO:" in x and "%s read back" % term in x)]
    both = any(x.startswith("(i)") for x in named3) and any(x.startswith("(iii)") for x in named3)
    rep.append("PLANT 3 (the member row of %s dropped from the region of %s on STANDS-ON): %s" % (gone, term, "red" if (not red3 and both) else "STAYS GREEN OR WRONG RED"))
    rep += ["    " + x for x in named3]
    ok = ok and not red3 and both
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the text of the store

def _wrap(items, indent="    ", width=110):
    """The items joined by '; ' on lines no wider than `width`; every line but the last ends with ';'."""
    lines, cur = [], []
    for it in items:
        if cur and len(indent) + len("; ".join(cur + [it])) + 1 > width:
            lines.append(indent + "; ".join(cur) + ";")
            cur = []
        cur.append(it)
    if cur:
        lines.append(indent + "; ".join(cur))
    return lines


def store_text(terms, nest, store, ledger_path="", nesting_path=""):
    """The store as text for the eye: the counts, the closure line of W01, the nine words, then every region with its members, each beside its word."""
    words = dict((t[0], t[1]) for t in terms)
    ids = [t[0] for t in terms]
    out = ["REGION STORE (AWIG-VE1): every term's region on each axis as rows, read back by id",
           "ledger: %s" % os.path.basename(ledger_path), "nesting table: %s" % os.path.basename(nesting_path),
           "A region of a term holds the term and every term nested in it by the links of the axis; a child is nested in its parent (the word EM, or NS for an edge child).",
           "COUNTS terms %d, regions %d, member rows %d" % (len(ids), len(store.regions), sum(len(r["members"]) for r in store.regions.values())), ""]
    root = store.ask_term(ROOT, vw.STANDS_ON)
    out.append("CLOSURE STANDS-ON %s %s: the region %s holds %d of %d terms (itself and %d standing on it)" % (
        ROOT, words[ROOT], root["id"], len(root["members"]), len(ids), len(root["members"]) - 1))
    out.append("")
    out.append("THE NINE WORDS (STANDS-ON): id, region id, word, terms the region holds (itself included), terms standing on it")
    for w in [w for w in NINE if w in set(ids)]:
        a = store.ask_term(w, vw.STANDS_ON)
        out.append("  %s\t%s\t%s\t%d\t%d" % (w, a["id"], words[w], len(a["members"]), len(a["members"]) - 1))
    out.append("")
    for ax in AXES:
        out.append("AXIS %s" % ax)
        for rec in store.regions.values():
            if rec["axis"] != ax:
                continue
            tid = rec["term"]
            out.append("REGION %s %s %s %s: %d terms (itself and %d nested in it)" % (rec["id"], ax, tid, words[tid], len(rec["members"]), len(rec["members"]) - 1))
            out += _wrap(["%s %s" % (m, words[m]) for m in rec["members"]])
        out.append("")
    return "\n".join(out)


def ask_lines(terms, store, arg):
    """The report lines for one --ask argument: z.<id>, or TERM:AXIS."""
    words = dict((t[0], t[1]) for t in terms)
    if ":" in arg:
        term, _, axis = arg.partition(":")
        a = store.ask_term(term, axis)
    else:
        a = store.ask(arg)
    if not a["found"]:
        return ["%s: %s" % (arg, a["answer"])]
    head = "%s %s %s %s: %d terms" % (a["id"], a["axis"], a["term"], words.get(a["term"], ""), len(a["members"]))
    return [head] + _wrap(["%s %s" % (m, words.get(m, "")) for m in a["members"]])


# ---------------------------------------------------------------------------------------------------------------------------------- main

def walk_check(records=24, seed=1):
    """-> (ok, report lines). THE CHECK MODE OVER RANDOM SMALL RECORDS (design/88 [L3]): each record is a few things and the steps between them (a plain linear generator, no import); every record is walked up and down from one start and from two, and the answer of the walk is asked of
    words.world. One in six records holds a ring, which the formula refuses (counted, not compared). Zero questions asked is red (I3)."""
    global CHECK, _ASKED, _EVERY, _LIMIT
    kept = (CHECK, _ASKED, _EVERY, _LIMIT)
    counts = tie_on()
    state = [seed * 2654435761 % 2147483647 or 1]

    def rnd(n):
        state[0] = (state[0] * 48271) % 2147483647
        return state[0] % n
    rep = []
    try:
        for k in range(records):
            n = 2 + rnd(7)
            things = ["t%d" % i for i in range(n)]
            up = {}
            for i in range(n):
                for j in range(i + 1, n):
                    if rnd(100) < 35:
                        up.setdefault(things[i], []).append(things[j])
            if k % 6 == 5:
                up.setdefault(things[n - 1], []).append(things[rnd(n - 1)])          # a ring
            kids = {}
            for a, bs in up.items():
                for b in bs:
                    kids.setdefault(b, []).append(a)
            for starts in ([things[rnd(n)]], sorted(set([things[rnd(n)], things[rnd(n)]]))):
                chain_reach(starts, lambda y: up.get(y, ()))
                chain_reach(starts, lambda y: kids.get(y, ()), down=True)
        rep.append(tie_report())
        ok = counts["asked"] > 0 and not counts["broken"]
        rep.append("walk-check: %d random records, %s" % (records, "every answer of the walk equal to word 13's" if ok else "RED (no question asked, or a difference)"))
    except WalkTieBroken as e:
        rep.append("walk-check: STOPPED BY NAME: %s" % e)
        ok = False
    finally:
        CHECK, _ASKED, _EVERY, _LIMIT = kept
    return ok, rep


def main(argv):
    args = list(argv)
    if args and args[0] == "--walk-check":
        ok, rep = walk_check(*[int(x) for x in args[1:3]])
        sys.stdout.write("\n".join(rep) + "\n")
        return 0 if ok else 1
    paths = {"--nesting": DEFAULT_NESTING, "--ledger": DEFAULT_LEDGER, "--figures": None, "--write-lines": None, "--write-store": None, "--ask": None}
    deltas = []
    plants = False
    while args:
        a = args.pop(0)
        if a == "--plants":
            plants = True
        elif a == "--delta" and args:
            deltas.append(args.pop(0))
        elif a in paths and args:
            paths[a] = args.pop(0)
        else:
            sys.stderr.write("usage: region_store.py [--plants] [--ledger P] [--nesting P] [--delta P]... [--figures P] [--write-lines P] [--write-store P] [--ask ID_OR_TERM:AXIS]\n")
            return 3
    try:
        vw.pin_standing(paths["--ledger"], paths["--nesting"])      # AWIG-CC2G: a standing file is hashed (the writer's constants) before one byte of it is parsed; a caller's own file is not pinned
        terms = read_terms(paths["--ledger"], deltas)
        nest, _ = vw.read_nesting(paths["--nesting"])
        figures = read_figures(paths["--figures"]) if paths["--figures"] else None
        if paths["--ask"]:
            rows, table, lines = build(terms, nest)
            sys.stdout.write("\n".join(ask_lines(terms, Store(lines, table), paths["--ask"])) + "\n")
            return 0
        if plants:
            ok, rep = run_plants(terms, nest, figures)
        else:
            ok, rep = run_checks(terms, nest, figures=figures)
            if ok:
                rows, table, lines = build(terms, nest)
                if paths["--write-lines"]:
                    with open(paths["--write-lines"], "w", encoding="utf-8", newline="") as fh:
                        fh.write("".join(lines))
                if paths["--write-store"]:
                    with open(paths["--write-store"], "w", encoding="utf-8", newline="") as fh:
                        fh.write(store_text(terms, nest, Store(lines, table), paths["--ledger"], paths["--nesting"]))
    except (OSError, vw.VocabRefused, line_form.LineFormRefused, RegionRefused, KeyError, ValueError) as e:
        sys.stderr.write("cannot run: %s\n" % e)
        return 2
    sys.stdout.write("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
