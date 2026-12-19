#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader that shows the rows of a scratch record through a view's declaration, written as rows:
# the view's regions, its transformation kind, its time measure, positions or names, what it preserves and what it loses; it recovers each preserved thing from the output, measures each loss, and projects a tree and a table from regions;
# it opens no file of the record, writes no row of a record, signs nothing, decides nothing and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""reader.py - THE READER (AWIG-VE4; design/79 v0.35 section 9 'views and visibility', design/77 section 9 DF7, design/80 B5 and section 4).

    python3 tools/views/reader.py --scratch [--write DIR]     every view of the scratch set shown (VIEWS-SHOWN.txt) and the old kinds mapped (KEY-VIEWS.tsv), written when a directory is given
    python3 tools/views/reader.py --check                     the checks A2 (i) to (vi) on the scratch set, printed
    python3 tools/views/reader.py --plants                    the three plants, each made on a copy and each red
    python3 tools/views/reader.py --keys                      the old view kinds, each a view of the set or a KEY-VIEWS line with its reason

THE THREE PARTS (plan list v3, Addendum 3 item 3). The VIEW is a filter list over the record, written as rows. THE READER is this module: a function that shows the rows the view's regions hold through the view's declaration, never the
record and never a decision. The stamper (the compliance gate at the view, CC8's per-view loop) is not here: this module calls no gate, no check loop and no rule.

THE RECORD is a list of text lines in the written form of tools/refound/line_form.py (the region store writes the regions: a `region` row with its `holds` rows). Beside the store's two acts the scratch record carries:
  alias   (extra: the viewer class)   object a thing, payload {name}: the name a viewer class calls the thing (a quality value kept by a relationship row, design/79 word 24; never a second identity)
  scope   (extra: the axis)           object a box, target a class: one region of the interaction space (the rules' form of tools/gate_loop)
  the declaration of a view, one row each:  vkind (filter | latest | earlier | table | tree), vfor (target: the viewer class), vregion (extra: the axis, target: a class, payload {box}),
  vsegment (extra: time, payload {box, lo, hi}: a filter on time values), vmeasure (extra: seconds), vshows (extra: positions | names), vhides (extra: a field), vpreserves and vloses (extra: a label),
  vof (target: a box) and vcolumn (extra: an axis) for a table or a tree.
  and the EVENT rows: any row whose action is a plain name other than the seed act `create` (actor, operation, object, target, the rule cited, the occurrence time).

A VIEW SHOWS THE ROWS ITS REGIONS HOLD (union of its boxes; a box holds a row when the row's value on every axis the box names is a member of the box's class, asked of the region query of tools/foundation/region_query.py, and
its time lies in the box's segment, asked of the words module's region), TRANSFORMED BY ITS DECLARATION:
  names     every thing shown by the alias its viewer class gives it; a thing with no alias in the viewer's map is refused by name, never shown as an id
  positions the row's id and every thing's id (z. and the base62 birth number)
  time      shown at the view's measure (words.time over the floored marks: a mark not on the measure is refused by the word); the floor is a declared loss
  ONLY THE OS SEES IDS AND EXACT TIMES (the owner, 3 Nov): a view of any viewer class but the OS that shows positions or a measure of one second is refused by name.
Transformation kinds: filter (the rows), latest (per thing, the row with the greatest line position among the rows held: design/79 section 5.0, L3 and L10, a thing read from its latest row), earlier (the held rows with a later
held row for the same thing: a filter on line position, section 9), table (the box view of regions on named axes), tree (the nesting among regions that never overlap, each region's parent the smallest region holding it),
composite (AWIG-VE4 resume 3: latest per thing, kept only for a thing that exists at the view's time), in-force (the rules in force at the view's time), ended (AWIG-VW2: every version of a rule whose segment in force has ended at the view's time). A KIND IS APPLIED ONCE TO A ROW (AWIG-VW2): a view with members shows the rows of its own boxes reduced by its own kind, united with its members' shown rows as they are; a view with members and no box of its own declares the kind filter, and is refused by name otherwise.

THE DECLARATION FORM (AWIG-VE4 resume 3, mtr :9772 section 1 and :9779). A declaration or an alias may be written as a row of the action CREATE-VIEW whose OBJECT carries the detail `<declaration word>-<value>`: the word one of DECL_ACTS, written as
its id (the copy) or its name (the scratch record); the value what the old form held in the action's detail; the target and the payload as they were. An alias is the same with the word alias, its value the ID OF A BLOB THING (mtr :9809 (1)) and its viewer the row's target: the blob thing's
birth row carries the sha256 of the text as its object's detail, and the text is the file blobs/<hash> of the content store, checked against the hash (refused by name: no-blob-row, blob-missing, blob-hash-mismatch). The old form
(the word as the action, its value as the action's detail) stays read, for the scratch set. A CREATE-VIEW row with no detail is a birth. A detail whose word is no declaration word is refused by name (not-a-declaration-word): the row is read as nothing and listed
in Record.refused, never guessed.

AN EVENT (mtr :9812): a row with a plain action name, an actor, and an object that is a name or a name with a detail (a value of the thing, as a decision's existence 0 or a draft's parameter) is an event of that thing.

THE VIEW'S TIME (composite, in-force and ended only): show(rec, view, at) with `at` a line position, None the line after the last row.
  composite  a thing exists at the view's time by the SAME life reading as a rule's (region_query.in_force over the thing's own rows, mtr :9809 (3c)): from the thing's first row (included) to the first decision row over it that
             region_query.life_kind reads as an end (the detail existence 0; included), and again from the line after a later decision with existence 1. The reader holds no end word. The rows shown are the latest row per thing among the rows held, of the things that exist.
  in-force   the rows region_query.in_force returns for the rules (an outcome row or a decision row over them) at the view's time, with the cut at the record's oath row.
  ended      the rows of each version of a rule whose segment in force (region_query.segments_in_force, the cut the record's oath row) ended at or before the view's time: a version's rows are the rule's own rows laid after the in-force row of the segment before it, up to and including its own in-force row.

DF7 (design/77 section 9): the declaration carries what the view preserves and what it loses. PRESERVED labels are recovered from the OUTPUT TEXT alone (the alias inverted, the time floored back, the id read) and compared with the record's rows;
LOSSES are MEASURED: a field is lost when changing it in the rows held leaves the output unchanged. The measured losses must equal the declared losses; an undeclared loss is red, a declared loss that comes back is red. The label is never a frozen copy.
"""
import sys

sys.dont_write_bytecode = True

import ast
import datetime
import hashlib
import importlib.util
import json
import os
import re
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OLD_VIEWS = os.path.join(REPO, "src", "awigos", "kernel", "views.py")          # named for the one maker script and for a caller that reads a source of its own; no making step opens it
KC_NAME = "awigos_constitution_kept_old_code"


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import words
from . import region_query as rq
from . import births as BR          # NOTE[SW6E-M1B] the births of a record and their place are the one module's (design/88 [L2], [L4])
rs = rq.rs
line_form = rs.line_form
CREATOR, CREATE = rs.CREATOR, rs.CREATE
TIME = "2026-11-02T00:00:00+00:00"

ALIAS, SCOPE = "alias", "scope"
V_KIND, V_FOR, V_REGION, V_SEGMENT, V_MEASURE, V_SHOWS, V_HIDES, V_PRESERVES, V_LOSES, V_OF, V_COLUMN, V_SOURCE, V_UNION = (
    "vkind", "vfor", "vregion", "vsegment", "vmeasure", "vshows", "vhides", "vpreserves", "vloses", "vof", "vcolumn", "vsource", "vunion")
VIEW_ACTS = (V_KIND, V_FOR, V_REGION, V_SEGMENT, V_MEASURE, V_SHOWS, V_HIDES, V_PRESERVES, V_LOSES, V_OF, V_COLUMN, V_SOURCE, V_UNION)
SOURCES = ("events", "scope")              # NOTE[VE4] a view's rows: the event rows of the record, or the scope rows (a rule's scope on one axis: operation = the axis, object = the rule, target = the class)
DECL_ACTS = (ALIAS, SCOPE) + VIEW_ACTS
COMPOSITE, IN_FORCE = "composite", "in-force"            # NOTE[VE4-R3] the two kinds of the third resume: latest per thing intersected with the thing's existence at the view's time; the rules in force at the view's time
ENDED = "ended"            # archi :9867, :9846 (one more choice of the kinds): every version of a rule whose segment in force has ended at the view's time, by a decision with existence 0 or by a later decision on the same id
FILTER_KINDS = ("filter", "latest", "earlier", COMPOSITE, IN_FORCE, ENDED)
REDUCING_KINDS = ("latest", "earlier", COMPOSITE, IN_FORCE, ENDED)          # the kinds that choose among the rows of a view's OWN boxes: a view with members and no box of its own has none to choose among and is declared filter
KINDS = FILTER_KINDS + ("table", "tree")
CREATE_VIEW = "CREATE-VIEW"      # NOTE[VE4-R3] mtr :9772 section 1: a declaration row is the action CREATE-VIEW, the object the view with the detail `<declaration word>-<value>` (the record's own parameter form, tools/foundation/row_check.py c4); an alias row the same with `alias-<text>` and the viewer as its target
DRAFT_ACT, LIFE_REGION_ACTS = "draft-rule", ("outcome", "cite", "narrows")         # NOTE[VE4-R3] the caller's mapping of its own words to the four kinds region_query.in_force takes (the loop's, tools/gate_loop/loop.py DRAFT and REGION_ROWS; a scope row is the fifth region row); region_query.in_force and life_kind do the reading
MEASURES = (1, 60, 3600, 86400, 604800)            # NOTE[VE4] the measures a view may declare: a second (exact), a minute, an hour, a day, a week; the text shown for each is the coarsest unit it resolves
OFFICE = "recording-office"      # NOTE[VE4] the thing whose row is the oath: design/79 section 4 step 6, 'the writer, the OS's body holding the recording office, takes office by the oath row'; the oath row's object is this thing (with the block's hash as its one detail) and its target is the body
SCRATCH_BODY = "the-os"          # the scratch set's own name for its body; the reader reads the body from the oath row of whatever record it is given (Record.os_body) and never from a name
OS_VIEWER = SCRATCH_BODY         # kept for the tools that build over the scratch set (tools/stamper/stamp.py reads it); this reader does not read it
SEG_UNIT = 3600
EVENT_AXES = ("actor", "operation", "object", "target", "cite")
FIELD_LABELS = ("row-id", "time", "actor", "operation", "object", "target", "cite")        # the fields of a row a view may show
THING_FIELDS = EVENT_AXES
COMMON_LABELS = ("rows-held", "order")
LOSS_ONLY = ("time-finer-than-measure", "earlier-rows", "later-rows")
REL_LOSSES_TREE = ("touching", "overlap", "multi-parent")
REL_LOSSES_TABLE = ("nesting", "touching", "overlap")

# the names of the refusals
BAD_KIND, NO_VIEWER, BAD_MEASURE, OS_ONLY, NO_ALIAS, ALIAS_TWICE, EMPTY_REGION = (
    "bad-kind", "no-viewer", "bad-measure", "ids-and-exact-times-are-the-os-only", "no-alias-in-view", "alias-names-two-things", "empty-region")
NOT_A_WORD, NO_BLOB_ROW = "not-a-declaration-word", "no-blob-row"
UNION_NO_OWN_ROWS = "union-kind-without-rows-of-its-own"          # a view with members and no box of its own, whose kind chooses among its own rows (latest, earlier, composite, in-force, ended), is refused by this name
UNION_CYCLE, UNION_NO_ROWS = "union-cycle", "union-of-a-view-without-rows"        # NOTE[VE4-R5] mtr :9859 section 2 item 2: a view that unions itself, directly or through other views, is refused by this name and never loops; a table or a tree has lines of text and no rows to unite
HASH_PREFIX = "sha256:"
OVERLAPPING, TOUCHING, EQUAL_REGIONS, NO_SUCH_VIEW, BAD_SHOWS, NOT_ON_AXIS = (
    "overlapping-regions", "touching-regions", "equal-regions", "no-such-view", "bad-shows", "not-a-box-axis")


class ViewRefused(ValueError):
    """A refusal; .name is one of the names above; .listing holds what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


# ---------------------------------------------------------------------------------------------------------------------------------- time

def epoch(text):
    return int(datetime.datetime.fromisoformat(text).timestamp())


def epoch_safe(text):
    try:
        return epoch(text)
    except (ValueError, TypeError):
        return 0


def time_text(t, m):
    """The mark t shown at the measure m: the coarsest unit the measure resolves; the exact second only at m = 1."""
    d = datetime.datetime.fromtimestamp(t, datetime.timezone.utc)
    if m == 1:
        return d.isoformat()
    if m % 86400 == 0:
        return d.strftime("%Y-%m-%d")
    if m % 3600 == 0:
        return d.strftime("%Y-%m-%dT%H")
    return d.strftime("%Y-%m-%dT%H:%M")


def parse_time_text(text, m):
    """The mark a shown time stands for, read back from the text alone."""
    if m == 1:
        return epoch(text)
    fmt = "%Y-%m-%d" if m % 86400 == 0 else ("%Y-%m-%dT%H" if m % 3600 == 0 else "%Y-%m-%dT%H:%M")
    return int(datetime.datetime.strptime(text, fmt).replace(tzinfo=datetime.timezone.utc).timestamp())


def bucket_marks(m, ts):
    """{floored mark: its position at the measure}, the positions read by the words module's time over the floored marks; a mark not on the measure is refused by the word."""
    floors = sorted(set(t // m * m for t in ts))
    if not floors:
        return {}
    ref = words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=m)
    t = words.time(ref, floors, 0, len(floors) - 1)
    return dict(zip(floors, t["positions"]))


REF_ONE = words.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1)


# ---------------------------------------------------------------------------------------------------------------------------------- the record

class AxisQuery(rq.Query):
    """The region query over the axes given (the same words and rules table as the module's; NOTE[VE4] rq.Query builds its sets over the two vocabulary axes only, as tools/gate_loop does)."""

    def __init__(self, store, ids, axes, region_ids):
        self.ids = list(ids)
        self.rules = dict(rq.RELATION_WORD)
        self.default_word = rq.DEFAULT_WORD
        self.sets = {}
        for ax in axes:
            self.sets[ax] = {}
            for t in self.ids:
                rid = region_ids.get((ax, t))        # NOTE[VE4] a region by the id the record holds (region_ids), not by the spelling Store.ask_term composes
                if rid is not None:
                    self.sets[ax][t] = frozenset(store.ask(rid)["members"])


class Record(object):
    """The record read back from its lines: the store's regions, the aliases per viewer class, the boxes' scopes, the views' raw declarations and the event rows."""

    def __init__(self, lines, table, axis_key=None, blobs=None):
        self.lines = readable_lines(lines, table, blobs) if blobs else list(lines)       # NOTE[VE4] blobs: the folder of the content store beside the candidate; a blob reference an alias or a declaration row holds is read by its hash
        self.table = table
        self.axis_key = dict(axis_key or {})         # the reader's axis name -> the key the store writes it under (the candidate writes every axis as an id)
        self.store = rs.Store(self.lines, table)
        self.region_ids = {}                                  # NOTE[VE4] (axis as the region row holds it, term the row's target) -> the region's id: each id of the store's own read-back asked of Store.ask; the record's region rows are the source, no name is composed (the copy writes the axis as an id in the detail and RGN.<axis name>.<term> as the name, so Store.id_of's spelling misses every region of it)
        for rid in self.store.regions:
            a = self.store.ask(rid)
            self.region_ids.setdefault((a["axis"], a["term"]), rid)
        self._names = None                                   # NOTE[SW6E-VN1] the name every viewer class gives a thing, COMPUTED at the line from the record's own table (things_named), made once when first asked; no alias row is read
        self._aliases = None
        self._inverse = None
        self.scopes = {}
        self.raw = {}
        self.view_order = []
        self.events = []
        self.scope_events = []
        self.os_body = None                                  # the thing that takes the recording office, read from the oath row (object: the office, target: the body)
        self.cut = None                                      # NOTE[VE4-R3] the line position of that oath row: the cut region_query.in_force takes (the creator's last act)
        self.existence = rq.EXISTENCE_NAME if rq.EXISTENCE_NAME in set(table.names.values()) else None      # NOTE[VE4-R3] the record births the existence parameter or it does not (the copy births none: every decision then reads as a decision)
        self.first_pos = {}                                  # thing -> the line position of the first row that names it as its object (its row); NOTE[SW6E-M1B] made once by the births module's first_births from the rows' things (_life_row), after the pass
        self._row_things = [None] * len(self.lines)          # NOTE[SW6E-M1B] the thing each row is about for the births (the form _life_row reads), None for a row of another form
        self.life = {}                                       # rule -> [(line position, kind)] the rows region_query.in_force takes, kinds IF_REGION, IF_DRAFT, IF_DECIDE, IF_RETIRE
        self.row_at = {}                                     # line position -> the event of a row in self.life (the row an in-force view shows)
        self.ends = {}                                       # thing -> [line positions of the decision rows over it that life_kind reads IF_RETIRE]
        self.rule_marks = set()                              # the things that are rules: an outcome row or a decision row over them (a view's box has scope rows and neither)
        self._life_memo = {}
        self.blob_hash = {}                                  # NOTE[VE4-R3] thing -> the hex of the sha256 its blob row carries
        self.blobs = blobs
        self.refused = []                                    # NOTE[VE4-R3] the CREATE-VIEW rows whose detail is no declaration (position, view, detail, the name of the refusal): read as nothing, never guessed
        for pos, ln in enumerate(self.lines, 1):
            row, times, _ = line_form.decode_line(ln, table)
            act = row["action"]
            obj = row.get("object")
            if self.cut is None and oath_form(row):
                self.os_body = row["target"]          # NOTE[VE4-R4] mtr :9827 section 2: the oath row is read by its place and form (oath_form): the first row of a birth act whose object is the office and whose target is the body; a CREATE-VIEW alias row of the office, or a later row of the office, is never the oath
                self.cut = pos
            self._life_row(pos, row, times)
            if isinstance(obj, line_form.Detailed) and obj.extra.startswith(HASH_PREFIX):
                self.blob_hash[obj.value] = obj.extra[len(HASH_PREFIX):]          # NOTE[VE4-R3] a blob row: the thing's birth carries the hash of its text as its object's detail (tools/refound/lift.py HASH_PREFIX)
            read_as_declaration = act == CREATE_VIEW and isinstance(obj, line_form.Detailed) and not obj.extra.startswith(HASH_PREFIX)          # NOTE[VE4-R4] mtr :9827 section 1: a blob thing born by CREATE-VIEW (its object's detail the hash of its text) is a blob birth like any other, collected above by that detail; it is no declaration attempt and is not listed in self.refused
            if read_as_declaration:
                try:
                    word, value = self.declaration_detail(obj.extra)
                except ViewRefused as e:
                    # NOTE[VE4-R3] a detail that is no `<declaration word>-<value>` is refused BY NAME and never guessed: the row is read as no declaration and is listed in self.refused with the refusal's name. It is not raised here: the copy
                    # holds 35 CREATE-VIEW rows whose parameter is `text` (a view's text, tools/refound), so a raise would make the whole record unreadable (raised to mtr; the raise is declaration_detail's)
                    self.refused.append({"pos": pos, "view": obj.value, "detail": obj.extra, "name": e.name})
                    read_as_declaration = False          # NOTE[VE4-R3] resume 3 take 2 (mtr :9812): read as no declaration, it is still a row of its thing with an object detail, so an event
                else:
                    row = dict(row, object=obj.value)
                    if word == ALIAS:
                        viewer = row.get("target")
                        if not isinstance(viewer, str):
                            raise ViewRefused(NO_VIEWER, "the alias row of %s names no viewer as its target" % obj.value, [obj.value])
                        pass          # NOTE[SW6E-B4A2] an alias row of the old form (a scratch record's, or an older copy's) is met and read as no name and kept nowhere: a view names a thing by a reading (things_named)
                    else:
                        self._declare(word, value, row, pos, times)
                    continue
            if isinstance(act, line_form.Detailed):
                kind, extra = act.value, act.extra
                if kind == ALIAS:
                    if "name" not in (row.get("payload") or {}):
                        continue                  # NOTE[VE4] an alias whose payload is a reference to a blob is not read here (as every candidate payload): no alias is read from it
                    continue                  # NOTE[SW6E-VN1] an alias row of the old form is read as no name: a view names a thing by a reading (things_named)
                elif kind in DECL_ACTS:
                    self._declare(kind, extra, row, pos, times)
                continue
            thing = obj.value if isinstance(obj, line_form.Detailed) else obj          # NOTE[VE4-R3] take 2 (mtr :9812): a row whose object carries a detail (a value of a thing, the record's own form) is an event of that thing
            if act == CREATE or not isinstance(act, str) or not isinstance(thing, str) or not isinstance(row.get("actor"), str):
                continue                  # NOTE[VE4] a row of another form (a kind mark, a NOT, a list, no object) is no event row of this reader
            self.events.append({"pos": pos, "actor": row["actor"], "operation": act, "object": thing, "target": row.get("target") if isinstance(row.get("target"), str) else None,
                                "cite": row.get("rule_cited") if isinstance(row.get("rule_cited"), str) else None, "t": epoch_safe(times[2])})
        self.first_pos = BR.first_births(self._row_things, start=1)          # NOTE[SW6E-M1B] the first row that names each thing, by the births module
        self.terms = []
        for rec in self.store.regions.values():
            if rec["term"] not in self.terms:
                self.terms.append(rec["term"])
        self.axes = sorted(set(rec["axis"] for rec in self.store.regions.values()))
        self.query = AxisQuery(self.store, self.terms, self.axes, self.region_ids)
        self.scan = scan_sets(self.lines, table)
        self._world_sets(axis_key)
        self.pool = dict((f, sorted(set(e.get(f) for e in self.events if e.get(f) is not None))) for f in EVENT_AXES)

    def _world_sets(self, axis_key):
        """AWIG-SW6E BUILD 4A-3 (b), item (3) (archi :13145, :13146; mtr's text 3fb7f9db): the member set of a class told by a world is THE EVALUATOR's (the things of the axis whose recorded chain reaches the world, the decider's own reading loop.Record.computed_member), never the rows that list members: the generator writes
        no member row for such a class. The class holds itself (its own holds row). The set stands in both the query's sets and the plain scan, so the two ways of the relation read one set. A record that holds no class by a world is left as it is."""
        from . import loop as GL          # read lazily: the decider is the reading, and this module is read by it too
        if not self.store.regions:
            return
        lrec = GL.Record(self.lines, self.table, axis_ids=bool(axis_key))
        if not lrec._sources:
            return
        for (ak, term), rid in self.region_ids.items():
            axis = lrec.axis_name(ak)
            told = lrec.computed_by(term, axis, None)
            if told is None:          # AWIG-SW6E PART KD-1: a kind set (OBJ.<k>, TGT.<k>) lists no member row of a thing that carries its kind link: its set is the evaluator's, the listed things and the things whose chain reaches one
                kset = lrec.kind_members(term, axis, None)
                if kset is not None:
                    self.query.sets.setdefault(ak, {})[term] = kset
                    self.scan[(ak, term)] = set(kset)
                continue
            if told[0] != "world":
                continue
            members = frozenset(x for x in lrec.things(axis) if told[1] in lrec.chain(x, axis, (), None)) | frozenset((term,))
            self.query.sets.setdefault(ak, {})[term] = members
            self.scan[(ak, term)] = set(members)

    # ---- the name of a thing, by a reading (NOTE[SW6E-VN1]): the same text for every viewer class, computed from the record's own table at the line
    def names(self):
        """{thing: the text every viewer class gives it}: things_named over the things of the pool that have a position, the text of a thing the table's name for its position cut at the mark # (a second thing of one word is spelled word#id)."""
        if self._names is None:
            pos_of = dict(self.table.births)
            text_of = dict((p, (n.split("#")[0] if isinstance(n, str) else n)) for n, p in pos_of.items())
            pool = set(v for f in EVENT_AXES for v in self.pool[f])
            self._names = things_named(self.lines, self.table, pos_of, text_of, set(k for k in pool if k in pos_of))
        return self._names

    def _viewers(self):
        return set(r["viewer"] for r in self.raw.values() if r["viewer"]) | ({self.os_body} if self.os_body else set())

    @property
    def aliases(self):
        """{viewer class: {thing: name}}: the one computed map for each viewer class a view names."""
        if self._aliases is None:
            n = self.names()
            self._aliases = dict((v, dict(n)) for v in self._viewers())
        return self._aliases

    @property
    def inverse(self):
        if self._inverse is None:
            self._inverse = dict((v, dict((t, k) for k, t in m.items())) for v, m in self.aliases.items())
        return self._inverse

    def axis_name(self, extra):
        """The axis a scope row names: its detail read as an id when it is one (the candidate writes every detail piece as an id), else the text."""
        try:
            return self.table.names.get(line_form.parse_id(extra), extra)
        except line_form.LineFormRefused:
            return extra

    def declaration_detail(self, text):
        """-> (word, value) of the detail `<declaration word>-<value>` a CREATE-VIEW row carries on its object (NOTE[VE4-R3] mtr :9772 section 1): the word is written as its id (the copy) or as its name (the scratch record) and must be one of DECL_ACTS;
        the value is the rest after the first hyphen (a value may hold hyphens, a word never does). A detail without a hyphen, or whose word is no declaration word, is refused by name (D3)."""
        left, sep, value = text.partition("-")
        word = self.axis_name(left) if left else left
        if not sep or word not in DECL_ACTS:
            raise ViewRefused(NOT_A_WORD, "the detail %r of a CREATE-VIEW row is no <declaration word>-<value>; the declaration words are %s" % (text, ", ".join(DECL_ACTS)), [text])
        return word, value

    def blob_text_of(self, value):
        """The text an alias row stands for: its value is the id (or, in a scratch record, the name) of a blob thing; the blob row of that thing carries the hash; the text is the file blobs/<hash> of the content store, its bytes checked against the hash.
        A value with no blob row is refused by name (no-blob-row)."""
        name = self.axis_name(value)
        h = self.blob_hash.get(name)
        if h is None:
            raise ViewRefused(NO_BLOB_ROW, "the alias value %r names no blob row (a thing whose birth carries a %s hash)" % (value, HASH_PREFIX), [value])
        return blob_text(self.blobs, h)

    def _declare(self, kind, extra, row, pos, times):
        """One declaration row, read in either form: kind the declaration word, extra its value, row with the view (or box) as its plain object."""
        if kind == SCOPE:
            self.scopes.setdefault(row["object"], {})[extra] = row["target"]
            self.scope_events.append({"pos": pos, "actor": row["actor"], "operation": self.axis_name(extra), "object": row["object"], "target": row.get("target") if isinstance(row.get("target"), str) else None,
                                      "cite": row.get("rule_cited"), "t": epoch_safe(times[2])})
        elif kind in VIEW_ACTS:
            self._collect(kind, extra, row)

    # ---- the life of a thing (NOTE[VE4-R3]): the rows region_query.in_force and life_kind read, kept as the record is read
    def _named_details(self, act, obj, tgt):
        out = []
        for piece in (act, obj, tgt):
            if isinstance(piece, line_form.Detailed):
                left, sep, right = piece.extra.partition("-")
                out.append((self.axis_name(left) + sep + right) if sep else piece.extra)          # the parameter is written as its id (the copy) or its name (the scratch record): read as the name, as life_kind is asked with the name
        return out

    def _life_row(self, pos, row, times):
        act, obj, tgt = row["action"], row.get("object"), row.get("target")
        name = act.value if isinstance(act, line_form.Detailed) else act
        thing = obj.value if isinstance(obj, line_form.Detailed) else obj
        if not isinstance(name, str) or not isinstance(thing, str) or not isinstance(row.get("actor"), str):
            return
        self._row_things[pos - 1] = thing
        if name == SCOPE and isinstance(act, line_form.Detailed) or name in LIFE_REGION_ACTS:
            kind = rq.IF_REGION
        elif name == DRAFT_ACT:
            kind = rq.IF_DRAFT
        elif name in rq.DECIDE_NAMES:
            kind = rq.life_kind(name, self._named_details(act, obj, tgt), self.existence)          # the ONE life reading (region_query): IF_DECIDE, IF_RETIRE or None; the details are read only for a decision row
        else:
            return
        if kind is None:
            return
        if kind == rq.IF_RETIRE:
            self.ends.setdefault(thing, []).append(pos)
        if kind in (rq.IF_DECIDE, rq.IF_RETIRE) or name == "outcome":
            self.rule_marks.add(thing)
        self.life.setdefault(thing, []).append((pos, kind))
        t = tgt.value if isinstance(tgt, line_form.Detailed) else tgt
        self.row_at[pos] = {"pos": pos, "actor": row["actor"], "operation": name, "object": thing, "target": t if isinstance(t, str) else None,
                            "cite": row.get("rule_cited") if isinstance(row.get("rule_cited"), str) else None, "t": epoch_safe(times[2])}

    def view_time(self, at=None):
        """The view's time, a line position: `at`, or the line after the last row when none is given (the state of the whole record)."""
        return len(self.lines) + 1 if at is None else at

    def exists_at(self, thing, at):
        """True when the thing exists at the line `at`: the ONE view of existence at a line (region_query.existence_at, the view of word 15 over word 12, tied to words.change in check mode, design/88 [L2], [L3]) asked of the thing's first row and the decision rows over it that
        life_kind reads (IF_DECIDE, IF_RETIRE). The life runs from the thing's first row (that row included) to the first decision row over it that life_kind reads as an end (that row included), and a later decision puts it back, from the line after it. This module keeps the
        rows as the record is read and the answers asked at one line; it holds no reading of its own."""
        k = (thing, at)
        if k not in self._life_memo:
            self._life_memo[k] = rq.existence_at(self.first_pos.get(thing), self.life.get(thing, ()), at)
        return self._life_memo[k]

    def in_force_rows(self, at):
        """The row each rule in force at the line `at` is in force FROM, in line order: region_query.in_force asked of the rule's life rows with the record's cut."""
        out = []
        for rule in self.life:
            if rule in self.rule_marks:
                p = rq.in_force(self.life[rule], at=at, cut=self.cut)
                if p is not None:
                    out.append(self.row_at[p])
        return sorted(out, key=lambda e: e["pos"])

    def ended_rows(self, at):
        """(archi :9867) The rows of every VERSION of a rule whose segment in force has ENDED at the line `at` (in line order). A segment is in force at its last line, the end row included (region_query.in_force), so it has ended from the line after it: it is shown at `at` when its last line is before `at`, and a rule is never in force and ended at one line: the segments are the ones region_query.segments_in_force gives
        (the one in-force reading's own, with the record's cut); a version's rows are the rule's own rows (the event rows over it, and its life rows) laid after the in-force row of the segment before it (from the rule's first row for the first segment) up to and
        including the in-force row of this segment. A rule never amended and never ended has one open segment and shows nothing; a segment closed by a later decision on the same id, or by a decision with existence 0, shows its version."""
        own = {}
        for e in self.events:
            if e["object"] in self.rule_marks:
                own.setdefault(e["object"], {})[e["pos"]] = e
        out = {}
        for rule in self.life:
            if rule not in self.rule_marks:
                continue
            rows = dict((p, self.row_at[p]) for p, _ in self.life[rule])
            rows.update(own.get(rule, {}))
            before = 0
            for row, (first, last) in rq.segments_in_force(self.life[rule], cut=self.cut) or ():
                if last is not None and last < at:
                    for p in rows:
                        if before < p <= row:
                            out[p] = rows[p]
                before = row
        return [out[p] for p in sorted(out)]

    def rows_of(self, decl, at=None):
        """The rows a view takes its regions over: the event rows (or the scope rows); for the composite kind only those of a thing that exists at the view's time; for the in-force kind the in-force row of each rule in force at it; for the ended kind the rows of each version of a rule whose segment has ended."""
        if decl.kind == IN_FORCE:
            return self.in_force_rows(self.view_time(at))
        if decl.kind == ENDED:
            return self.ended_rows(self.view_time(at))
        rows = self.scope_events if decl.source == "scope" else self.events
        if decl.kind == COMPOSITE:
            t = self.view_time(at)
            return [e for e in rows if self.exists_at(e["object"], t)]
        return rows

    def _collect(self, kind, extra, row):
        v = row["object"]
        if v not in self.raw:
            self.raw[v] = {"boxes": {}, "segments": {}, "hides": [], "preserves": [], "loses": [], "of": [], "columns": [], "kind": None, "viewer": None, "measure": None, "shows": None, "source": "events", "unions": []}
            self.view_order.append(v)
        r = self.raw[v]
        box = (row.get("payload") or {}).get("box", "1")
        if kind == V_KIND:
            r["kind"] = extra
        elif kind == V_FOR:
            r["viewer"] = row.get("target")
        elif kind == V_REGION:
            r["boxes"].setdefault(box, {})[extra] = row["target"]
        elif kind == V_SEGMENT:
            r["segments"][box] = (row["payload"]["lo"], row["payload"]["hi"])
        elif kind == V_MEASURE:
            r["measure"] = int(extra)
        elif kind == V_SHOWS:
            r["shows"] = extra
        elif kind == V_HIDES:
            r["hides"].append(extra)
        elif kind == V_PRESERVES:
            r["preserves"].append(extra)
        elif kind == V_LOSES:
            r["loses"].append(extra)
        elif kind == V_OF:
            r["of"].append(row["target"])
        elif kind == V_COLUMN:
            r["columns"].append(extra)
        elif kind == V_SOURCE:
            r["source"] = extra
        elif kind == V_UNION:
            r["unions"].append(row["target"])

    def declaration(self, view):
        if view not in self.raw:
            raise ViewRefused(NO_SUCH_VIEW, "no row declares the view %s" % view, [view])
        return Declaration(view, self.raw[view], self)

    # ---- a thing as a viewer sees it
    def thing_text(self, decl, name):
        if decl.shows == "positions":
            return self.table.id_of(name)
        a = self.aliases.get(decl.viewer, {}).get(name)
        if a is None:
            raise ViewRefused(NO_ALIAS, "the thing has no alias in the view of %s" % decl.viewer, [name])
        return a

    def thing_back(self, decl, text):
        if decl.shows == "positions":
            return self.table.names[line_form.parse_id(text)]
        back = self.inverse.get(decl.viewer, {}).get(text)
        if back is None:
            raise ViewRefused(NO_ALIAS, "the alias %r names no thing in the view of %s" % (text, decl.viewer), [text])
        return back

    def ak(self, axis):
        return self.axis_key.get(axis, axis)

    def class_dots(self, cls, axis):
        """The dots of the class's region on the axis, read back from the store: the argument the words module's region takes (no reading of membership here; NOTE[RT1-S1] the retired Record.member is gone, see in_region)."""
        rid = self.region_ids.get((self.ak(axis), cls))
        return tuple(dict.fromkeys(self.store.ask(rid)["members"])) if rid is not None else ()

    def relation(self, a, b, axes):
        """How box a stands to box b on the axes named: same, holds (b inside a), held_by, separate, touching or overlap; the per-axis answers of the region query joined by the box rule."""
        ba = dict((ax, self.query.sets[ax].get(self.scopes[a][ax])) for ax in axes)
        bb = dict((ax, self.query.sets[ax].get(self.scopes[b][ax])) for ax in axes)
        if rq.holds(ba, bb):      # NOTE[RT1-S1] a box holds a box, or is it: region_query.holds over the boxes' regions on every axis (AGREE2.tsv); a class with no region is None and holds nothing
            return "same" if rq.holds(bb, ba) else "holds"
        if rq.holds(bb, ba):
            return "held_by"
        return join_box([rq.WORD_ANSWER[self.query.word(self.scopes[a][ax], self.scopes[b][ax], ax)] for ax in axes])      # NOTE[RT1-S1] the boxes that hold neither way: separate, touching or overlap, which `holds` does not answer (CENSUS.tsv)

    def scan_relation(self, a, b, axes):
        """The same relation found a second way, from member sets read straight from the lines."""
        sa = [self.scan[(ax, self.scopes[a][ax])] for ax in axes]
        sb = [self.scan[(ax, self.scopes[b][ax])] for ax in axes]
        return join_sets(sa, sb)


def join_box(ans):
    if rq.SEPARATE in ans:
        return "separate"
    if all(x == rq.SAME for x in ans):
        return "same"
    if all(x in (rq.SAME, rq.HOLDS) for x in ans):
        return "holds"
    if all(x in (rq.SAME, rq.HELD_BY) for x in ans):
        return "held_by"
    if rq.ONE_COMMON in ans:
        return "touching"
    return "overlap"


def join_sets(sa, sb):
    """The box relation found from member sets: the per-axis answer is region_query.relation_answer, THE ONE relation of two sets (design/88 S10, M4: relation() read to its answer word through the rules table); then the same join as join_box."""
    return join_box([rq.relation_answer(x, y) for x, y in zip(sa, sb)])


def scan_sets(lines, table):
    """{(axis, class term): members} read straight from the region and holds rows, apart from the store and the query (the plain scan of membership)."""
    names, out = {}, {}
    for ln in lines:
        row, _, _ = line_form.decode_line(ln, table)
        act = row["action"]
        if isinstance(act, line_form.Detailed) and act.value == rs.REGION:
            names[row["object"]] = (act.extra, row["target"])
            out[(act.extra, row["target"])] = set()
    for ln in lines:
        row, _, _ = line_form.decode_line(ln, table)
        act = row["action"]
        if isinstance(act, line_form.Detailed) and act.value == rs.HOLDS and row["target"] in names:
            out[names[row["target"]]].add(row["object"])
    return out


def union_walk(rec, name, unions):
    """NOTE[VE4-R5] The union closure of a view, walked on the declared words: an undeclared view is refused by name (NO_SUCH_VIEW, as it always was), a view that is its own member through any path is refused by name (UNION_CYCLE), a member that is a table or a tree
    is refused by name (UNION_NO_ROWS). Two members that share a member (a diamond) are no cycle.
    NOTE[SW6E-M3] the closure is the ONE walk's (region_store.chain_reach, the view of word 13's Nested, design/88 [L2], [L4]): `unioned` says what one step is (the views a view unions, each checked as the walk meets it); a view is on a cycle when the walk from its own members reaches it again."""
    def unioned(view):
        out = list(unions if view == name else rec.raw[view]["unions"])
        for u in out:
            if u not in rec.raw:
                raise ViewRefused(NO_SUCH_VIEW, "the view %s unions %s, which no row declares" % (view, u), [u])
            if rec.raw[u]["kind"] in ("table", "tree"):
                raise ViewRefused(UNION_NO_ROWS, "the view %s unions %s, a %s: it shows lines of text and no rows" % (view, u, rec.raw[u]["kind"]), [u])
        return out
    for view in sorted(rs.chain_reach([name], unioned)):
        how = {}
        if view in rs.chain_reach(unioned(view), unioned, via=how):
            chain = rs.reach_path(how, view)
            path = [view] + chain[:0:-1] + [view] if len(chain) > 1 else [view, view]
            raise ViewRefused(UNION_CYCLE, "the view %s unions %s, which is already on the path %s" % (chain[1] if len(chain) > 1 else view, view, " -> ".join(path)), path)


class Declaration(object):
    """A view as its rows declare it, checked: a kind, a viewer, a measure, positions or names, and a region that names an axis."""

    def __init__(self, name, raw, rec):
        self.name = name
        self.kind = raw["kind"]
        self.viewer = raw["viewer"]
        self.boxes = dict((b, dict(ax)) for b, ax in raw["boxes"].items())
        self.segments = dict(raw["segments"])
        self.source = raw["source"]
        self.unions = list(raw["unions"])       # NOTE[VE4-R5] mtr :9859: a union view keeps ONLY its own boxes and segments; the rows of each unioned view come from that view's own declaration (select, shown_rows), reduced by that view's own kind before they are united (it was a copy of the boxes and the segments, tools/views/reader.py:530-536 at HEAD 39e43c8e5)
        union_walk(rec, name, self.unions)
        self.measure = raw["measure"]
        self.shows = raw["shows"]
        self.hides = list(raw["hides"])
        self.preserves = list(raw["preserves"])
        self.loses = list(raw["loses"])
        self.of = list(raw["of"])
        self.columns = list(raw["columns"])
        if self.kind not in KINDS:
            raise ViewRefused(BAD_KIND, "the view %s declares the kind %r" % (name, self.kind), [str(self.kind)])
        if self.unions and not self.boxes and self.kind in REDUCING_KINDS:          # a kind chooses among the rows of the view's OWN boxes; with none, the view's rows are its members' shown rows as they are (the kind filter)
            raise ViewRefused(UNION_NO_OWN_ROWS, "the view %s unions %s, has no box of its own and declares the kind %s, which chooses among a view's own rows: it has none; declare the kind filter" % (name, ", ".join(self.unions), self.kind), [name])
        if not self.viewer:
            raise ViewRefused(NO_VIEWER, "the view %s names no viewer class" % name, [name])
        if self.source not in SOURCES:
            raise ViewRefused(BAD_KIND, "the view %s declares the source %r" % (name, self.source), [str(self.source)])
        if self.kind in FILTER_KINDS:
            if self.measure not in MEASURES:
                raise ViewRefused(BAD_MEASURE, "the view %s declares the measure %r" % (name, self.measure), [str(self.measure)])
            if self.shows not in ("positions", "names"):
                raise ViewRefused(BAD_SHOWS, "the view %s shows %r" % (name, self.shows), [str(self.shows)])
            if self.shows == "positions" or self.measure == 1:
                if rec.os_body is None or self.viewer != rec.os_body:       # NOTE[VE4] the owner's rule of 3 Nov: only the OS sees ids and exact times; the OS is the body the record's oath row names (Record.os_body), and a record with no oath row has none
                    raise ViewRefused(OS_ONLY, "the view %s of %s shows positions or exact times; the body that holds the recording office is %s" % (name, self.viewer, rec.os_body), [name])
            for b in set(self.boxes) | set(self.segments):
                if not self.boxes.get(b) and b not in self.segments:
                    raise ViewRefused(EMPTY_REGION, "a box of %s names no axis" % name, [b])
                if not self.boxes.get(b):
                    raise ViewRefused(EMPTY_REGION, "a box of %s names no axis (a time segment alone reads as any other axis left out)" % name, [b])
            if not self.boxes and not self.unions:
                raise ViewRefused(EMPTY_REGION, "the view %s has no region" % name, [name])
            for ax in set(a for bx in self.boxes.values() for a in bx):
                if ax not in EVENT_AXES:
                    raise ViewRefused(NOT_ON_AXIS, "the axis %r is no axis of a row" % ax, [ax])
        else:
            for b in self.of:
                if b not in rec.scopes:
                    raise ViewRefused(EMPTY_REGION, "%s is no box" % b, [b])
            for ax in self.columns:
                for b in self.of:
                    if ax not in rec.scopes[b]:
                        raise ViewRefused(EMPTY_REGION, "the box %s names no class on the axis %s" % (b, ax), [b])
        self.box_ids = list(self.boxes)

    def fields(self):
        """The fields a filter-kind view shows, in column order."""
        out = []
        for f in FIELD_LABELS:
            if f == "row-id" and self.shows != "positions":
                continue
            if f in self.hides:
                continue
            out.append(f)
        return out


# ---------------------------------------------------------------------------------------------------------------------------------- selecting, reducing, showing

def in_region(rec, classes, point):
    """True when the point is IN the region that names one class on each axis (design/79 C11: a point is in the region when its value is a member of the class on every dimension): the words module's region, called with the
    classes' dots from the store. classes = {axis: class term}; point = {axis: value}, a value of None is in no class. This is the argument mapping only; the membership is read by words.region."""
    scope = {}
    for axis, cls in classes.items():
        dots = rec.class_dots(cls, axis)
        if not dots:
            return False          # NOTE[RT1-S1] C13, separate by default: a class no row gives a region holds no point; words.region refuses an empty order, so the empty case is answered here as the query answered it
        scope[axis] = dots
    return words.region(REF_ONE, scope, point=point)["holds"]


def box_holds(rec, decl, b, ev):
    # NOTE[RT1-S1] box_holds is kept as the mapping of one event row to the box's classes; the membership of each value is words.region (in_region), the time segment below is words.region too
    if not in_region(rec, decl.boxes[b], dict((axis, ev.get(axis)) for axis in decl.boxes[b])):
        return False
    seg = decl.segments.get(b)
    if seg is not None:
        # NOTE[VE4] a time segment is read in hours (SEG_UNIT): the words module's region walks the dots of a segment, so the marks are floored to the hour first; a segment of seconds would walk 10^5 dots per row
        if not words.region(REF_ONE, {"time": {"seg": (seg[0] // SEG_UNIT, seg[1] // SEG_UNIT)}}, point={"time": ev["t"] // SEG_UNIT})["holds"]:
            return False
    return True


def own_rows(rec, decl, at=None):
    """The event rows the view's OWN boxes hold, in line order (the region query asked per axis; a time segment asked of the words module). `at` is the view's time, a line position, read by the composite and the in-force kinds only."""
    out = []
    for ev in rec.rows_of(decl, at):
        held = any(box_holds(rec, decl, b, ev) for b in decl.box_ids)  # PLANT-1-SITE
        if held:
            out.append(ev)
    return out


def own_rows_scan(rec, decl, at=None):
    """The same rows found a second way, apart from the query: member sets read straight from the lines (the thing's existence and the rules in force are read by rows_of in both)."""
    out = []
    for ev in rec.rows_of(decl, at):
        for b in decl.box_ids:
            ok = True
            for axis, cls in decl.boxes[b].items():
                v = ev.get(axis)
                if v is None or v not in rec.scan.get((rec.ak(axis), cls), ()):
                    ok = False
            seg = decl.segments.get(b)
            if seg is not None and not (seg[0] // SEG_UNIT <= ev["t"] // SEG_UNIT <= seg[1] // SEG_UNIT):
                ok = False
            if ok:
                out.append(ev)
                break
    return out


def united_rows(rec, decl, at, own, shown_of):
    """A KIND IS APPLIED ONCE TO A ROW: a view that unions others shows the rows of its OWN boxes reduced by its own kind, united with the SHOWN rows of each unioned view AS THEY ARE (shown_of(rec, member declaration, at): the member's
    own boxes and unions, its own kind applied there), one copy of a row held twice, in line order. The view's own kind is never applied to a member's rows, so no cut of the united rows is made for the in-force and composite kinds either (rows_of cut the own
    rows already). A view with no union returns its own rows as they are (shown_rows reduces them)."""
    if not decl.unions:
        return own
    got = dict((r["pos"], r) for r in reduce_own(decl, own))
    for u in decl.unions:
        for r in shown_of(rec, rec.declaration(u), at):
            got.setdefault(r["pos"], r)
    return [got[p] for p in sorted(got)]


def select(rec, decl, at=None):
    """The rows the view holds: its own boxes' rows united with the shown rows of each view it unions (united_rows). For a view with no union they are the own rows BEFORE the view's own kind reduces them (reduce_rows does that); for a view with unions the own kind was applied to the own rows inside, and reduce_rows passes the united rows."""
    return united_rows(rec, decl, at, own_rows(rec, decl, at), shown_rows)


def select_scan(rec, decl, at=None):
    """The same rows found a second way (own_rows_scan for the own boxes, the members' rows by the same way): the reader's two ways of finding rows stay equal."""
    return united_rows(rec, decl, at, own_rows_scan(rec, decl, at), shown_rows_scan)


def shown_rows(rec, decl, at=None):
    """The rows a filter-kind view SHOWS: what select holds, reduced by the view's own kind (the rows a union takes from a unioned view)."""
    return reduce_rows(decl, select(rec, decl, at))


def shown_rows_scan(rec, decl, at=None):
    return reduce_rows(decl, select_scan(rec, decl, at))


def reduce_own(decl, rows):
    """latest: per object, the held row with the greatest line position; earlier: the held rows that have a later held row for the same object (NOTE[VE4] latest traces to design/79 5.0 L3 and L10, earlier is a line-position filter, section 9). filter, in-force and ended pass the rows
    (in-force and ended chose theirs in rows_of: the rules in force, the versions that have ended)."""
    if decl.kind in ("filter", IN_FORCE, ENDED):
        return list(rows)
    last = {}
    for r in rows:
        if r["object"] not in last or r["pos"] > last[r["object"]]:
            last[r["object"]] = r["pos"]
    if decl.kind in ("latest", COMPOSITE):
        return [r for r in rows if r["pos"] == last[r["object"]]]
    return [r for r in rows if r["pos"] != last[r["object"]]]


def reduce_rows(decl, rows):
    """The rows of a view reduced by its own kind, ONCE: a view with unions had its own kind applied to the rows of its own boxes in united_rows, and its united rows pass here as they are; a view with no union has reduce_own applied here."""
    if decl.unions:
        return list(rows)
    return reduce_own(decl, rows)


def cell(rec, decl, row, field, positions):
    if field == "row-id":
        return line_form.id_text(row["pos"])
    if field == "time":
        return time_text(row["t"] // decl.measure * decl.measure, decl.measure)
    v = row.get(field)
    return "_" if v is None else rec.thing_text(decl, v)


def render(rec, decl, rows):
    """The output lines of a filter-kind view: one line per row, the shown fields joined by a tab. Time is read through the words module at the declared measure."""
    marks = bucket_marks(decl.measure, [r["t"] for r in rows])
    out = []
    for r in rows:
        assert r["t"] // decl.measure * decl.measure in marks
        out.append("\t".join(cell(rec, decl, r, f, decl.shows == "positions") for f in decl.fields()))
    return out


def show(rec, view, at=None):
    """THE READER: the rows the view's regions hold, shown through its declaration. -> list of output lines. A tree or a table is shown by tree_lines and table_lines. `at`: the view's time, a line position (the composite and the in-force kinds read it; None is the line after the last row)."""
    decl = rec.declaration(view) if isinstance(view, str) else view
    if decl.kind == "tree":
        return tree_lines(rec, decl)
    if decl.kind == "table":
        return table_lines(rec, decl)
    return render(rec, decl, reduce_rows(decl, select(rec, decl, at)))


# ---------------------------------------------------------------------------------------------------------------------------------- recovery and loss (DF7)

def parse_lines(decl, lines):
    cols = decl.fields()
    out = []
    for ln in lines:
        cells = ln.split("\t")
        out.append(dict(zip(cols, cells)))
    return out


def recover(rec, decl, lines, label):
    """The preserved thing, read from the output text alone."""
    parsed = parse_lines(decl, lines)
    if label == "rows-held":
        return len(lines)
    if label == "order":
        return [tuple(recover_cell(rec, decl, p, f) for f in decl.fields()) for p in parsed]
    return [recover_cell(rec, decl, p, label) for p in parsed]


def recover_cell(rec, decl, p, f):
    text = p[f]
    if f == "row-id":
        return line_form.parse_id(text)
    if f == "time":
        return parse_time_text(text, decl.measure)
    return None if text == "_" else rec.thing_back(decl, text)


def truth_cell(decl, r, f):
    if f == "row-id":
        return r["pos"]
    if f == "time":
        return r["t"] // decl.measure * decl.measure
    return r.get(f)


def truth(decl, rows, label):
    if label == "rows-held":
        return len(rows)
    if label == "order":
        return [tuple(truth_cell(decl, r, f) for f in decl.fields()) for r in rows]
    return [truth_cell(decl, r, label) for r in rows]


def alt_value(rec, f, v):
    pool = rec.pool[f]
    for x in pool:
        if x != v:
            return x
    raise ViewRefused("probe-inconclusive", "no other value for %s" % f, [f])


def measured_losses(rec, decl, pre):
    """The losses of a filter-kind view, MEASURED: a field is lost when changing it in the rows held leaves the output unchanged. -> set of labels."""
    def lines(rows):
        return render(rec, decl, reduce_rows(decl, rows))
    base = lines(pre)
    lost = set()
    if lines([dict(r, pos=r["pos"] + 1000) for r in pre]) == base:
        lost.add("row-id")
    for f in THING_FIELDS:
        alt = [dict(r, **{f: alt_value(rec, f, r.get(f))}) for r in pre]
        if lines(alt) == base:
            lost.add(f)
    m = decl.measure
    moved = []
    for r in pre:
        t = r["t"]
        n = t + 1 if (t + 1) // m == t // m else (t - 1 if (t - 1) // m == t // m else None)
        moved.append(None if n is None else dict(r, t=n))
    if all(x is not None for x in moved) and lines(moved) == base:
        lost.add("time-finer-than-measure")
    if decl.kind in ("latest", "earlier", COMPOSITE):
        kept = reduce_rows(decl, pre)
        kept_pos = set(r["pos"] for r in kept)
        dropped = [r for r in pre if r["pos"] not in kept_pos]
        if not dropped:
            raise ViewRefused("probe-inconclusive", "the view %s drops no row, so no loss can be measured" % decl.name, [decl.name])
        alt = [dict(r, actor=alt_value(rec, "actor", r["actor"]), t=r["t"] + 7 * 86400) if r["pos"] not in kept_pos else r for r in pre]
        if lines(alt) == base:
            lost.add("earlier-rows" if decl.kind in ("latest", COMPOSITE) else "later-rows")
    return lost


def verify_filter(rec, decl):
    """-> {findings: [text], recovered: [label], measured: sorted losses, declared: sorted losses}. A finding is a red."""
    findings = []
    pre = select(rec, decl)
    scan = select_scan(rec, decl)
    if [r["pos"] for r in pre] != [r["pos"] for r in scan]:
        findings.append("the rows held differ from the plain scan: %d rows held, %d by the scan, %d only in the first" % (len(pre), len(scan), len(set(r["pos"] for r in pre) - set(r["pos"] for r in scan))))
    rows = reduce_rows(decl, scan)
    lines = render(rec, decl, reduce_rows(decl, pre))
    recovered = []
    for label in decl.preserves:
        if label not in COMMON_LABELS + FIELD_LABELS:
            findings.append("the preserved label %r is no label of a filter view" % label)
            continue
        if label not in COMMON_LABELS and label not in decl.fields():
            findings.append("the label %s is declared preserved but the view does not show it" % label)
            continue
        try:
            got = recover(rec, decl, lines, label)
        except (ValueError, KeyError) as e:
            findings.append("the preserved %s could not be recovered from the output: %s" % (label, e))
            continue
        if got != truth(decl, rows, label):
            findings.append("the preserved %s recovered from the output differs from the record's rows" % label)
        else:
            recovered.append(label)
    measured = measured_losses(rec, decl, pre)
    for lab in sorted(measured - set(decl.loses)):
        findings.append("undeclared loss: %s does not come back from the output and no vloses row says so" % lab)
    for lab in sorted(set(decl.loses) - measured):
        findings.append("declared loss %s is not a loss: the output changes with it" % lab)
    for f in FIELD_LABELS:
        if f in ("row-id",) and decl.shows == "positions" and f not in decl.preserves and f not in decl.loses:
            findings.append("the field %s is neither preserved nor lost in the declaration" % f)
        if f != "row-id" and f not in decl.preserves and f not in decl.loses and f != "time":
            findings.append("the field %s is neither preserved nor lost in the declaration" % f)
    for lab in COMMON_LABELS + ("time",):
        if lab not in decl.preserves:
            findings.append("the label %s is not declared preserved" % lab)
    return {"findings": findings, "recovered": recovered, "measured": sorted(measured), "declared": sorted(decl.loses), "lines": lines}


# ---------------------------------------------------------------------------------------------------------------------------------- the tree and the table

def box_label(rec, decl, b):
    return "%s [%s]" % (rec.thing_text(decl, b), ", ".join(rec.thing_text(decl, rec.scopes[b][ax]) for ax in decl.columns))


def tree_parents(rec, boxes, axes, rel=None):
    """{box: its parent or None}: the parent of a box is the smallest box holding it. Boxes that touch, overlap or are equal are refused by name, the pairs listed."""
    rel = rel or rec.relation
    bad = {}
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            r = rel(a, b, axes)
            if r in ("touching", "overlap", "same"):
                bad.setdefault(r, []).append("%s~%s" % (a, b))
    if bad:
        name = OVERLAPPING if "overlap" in bad else (TOUCHING if "touching" in bad else EQUAL_REGIONS)
        raise ViewRefused(name, "a tree holds regions that never overlap: %s" % "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in sorted(bad.items())),
                          ["%s:%s" % (k, p) for k, v in sorted(bad.items()) for p in v])
    parents = {}
    for b in boxes:
        holders = [h for h in boxes if h != b and rel(h, b, axes) == "holds"]
        parents[b] = None
        for h in holders:
            if all(o == h or rel(o, h, axes) == "holds" for o in holders):
                parents[b] = h
    return parents


def tree_lines(rec, decl):
    parents = tree_parents(rec, decl.of, decl.columns)
    out = []

    def walk(b, depth):
        out.append("  " * depth + box_label(rec, decl, b))
        for c in decl.of:
            if parents[c] == b:
                walk(c, depth + 1)
    for b in decl.of:
        if parents[b] is None:
            walk(b, 0)
    return out


def table_lines(rec, decl):
    out = ["\t".join(["box"] + [rec.thing_text(decl, ax) if ax in rec.aliases.get(decl.viewer, {}) else ax for ax in decl.columns])]
    for b in decl.of:
        out.append("\t".join([rec.thing_text(decl, b)] + [rec.thing_text(decl, rec.scopes[b][ax]) for ax in decl.columns]))
    return out


def recover_tree(rec, decl, lines):
    """-> ({alias-recovered box: [classes]}, {box: parent}) from the indentation and the text alone."""
    boxes, edges, stack = {}, {}, []
    for ln in lines:
        depth = (len(ln) - len(ln.lstrip(" "))) // 2
        text = ln.strip()
        alias, rest = text.split(" [", 1)
        classes = [rec.thing_back(decl, c) for c in rest[:-1].split(", ")]
        box = rec.thing_back(decl, alias)
        boxes[box] = classes
        del stack[depth:]
        edges[box] = stack[-1] if stack else None
        stack.append(box)
    return boxes, edges


def recover_table(rec, decl, lines):
    boxes = {}
    for ln in lines[1:]:
        cells = ln.split("\t")
        boxes[rec.thing_back(decl, cells[0])] = [rec.thing_back(decl, c) for c in cells[1:]]
    return boxes


def multi_parent(rec, boxes, axes):
    """The boxes of the set that have two or more smallest holders (holders that do not hold one another)."""
    out = []
    for b in boxes:
        holders = [h for h in boxes if h != b and rec.relation(h, b, axes) == "holds"]
        minimal = [h for h in holders if not any(o != h and rec.relation(h, o, axes) == "holds" for o in holders)]
        if len(minimal) >= 2:
            out.append(b)
    return out


def verify_projection(rec, decl):
    findings = []
    allboxes = [b for b in rec.scopes if not in_region(rec, {"object": "rules"}, {"object": b})]        # NOTE[RT1-S1] the membership is words.region (in_region); NOTE[VE4] the regions of the set are the scoped things that are not rules (a rule's scope rows are the scope_class view's rows)
    axes = decl.columns
    if decl.kind == "tree":
        lines = tree_lines(rec, decl)
        got_boxes, got_edges = recover_tree(rec, decl, lines)
        want_parents = tree_parents(rec, decl.of, axes, rel=rec.scan_relation)
        want_boxes = dict((b, [rec.scopes[b][ax] for ax in axes]) for b in decl.of)
        if got_boxes != want_boxes:
            findings.append("the boxes recovered from the tree differ from the record's scopes")
        if got_edges != want_parents:
            findings.append("the nesting recovered from the tree differs from the plain scan's")
        lost = set()
        for b in allboxes:
            if b in decl.of:
                continue
            try:
                tree_parents(rec, list(decl.of) + [b], axes)
                findings.append("the box %s is left out of the tree though it fits" % b)
            except ViewRefused as e:
                lost |= set(x.split(":")[0] for x in e.listing)
        if multi_parent(rec, allboxes, axes):
            lost.add("multi-parent")
        want = set(REL_LOSSES_TREE)
        recovered = ["boxes", "nesting"]
        for lab in decl.preserves:
            if lab not in recovered:
                findings.append("the preserved label %r is no label of a tree" % lab)
    else:
        lines = table_lines(rec, decl)
        got = recover_table(rec, decl, lines)
        if got != dict((b, [rec.scopes[b][ax] for ax in axes]) for b in decl.of):
            findings.append("the boxes recovered from the table differ from the record's scopes")
        kinds = set()
        for i, a in enumerate(decl.of):
            for b in decl.of[i + 1:]:
                r = rec.relation(a, b, axes)
                if r != rec.scan_relation(a, b, axes):
                    findings.append("the relation of %s and %s differs from the plain scan" % (a, b))
                if r in ("holds", "held_by"):
                    kinds.add("nesting")
                elif r in ("touching", "overlap"):
                    kinds.add(r)
        lost = kinds                                  # a table row holds a class name per axis, so no relation between two rows comes back (only equal rows read as equal)
        recovered = ["boxes"]
        for lab in decl.preserves:
            if lab not in recovered:
                findings.append("the preserved label %r is no label of a table" % lab)
    for lab in sorted(lost - set(decl.loses)):
        findings.append("undeclared loss: %s does not come back from the %s" % (lab, decl.kind))
    for lab in sorted(set(decl.loses) - lost):
        findings.append("declared loss %s is not a loss of the %s" % (lab, decl.kind))
    for lab in recovered:
        if lab not in decl.preserves:
            findings.append("the label %s is not declared preserved" % lab)
    return {"findings": findings, "recovered": recovered, "measured": sorted(lost), "declared": sorted(decl.loses), "lines": lines}


def verify(rec, view):
    decl = rec.declaration(view) if isinstance(view, str) else view
    return verify_projection(rec, decl) if decl.kind in ("tree", "table") else verify_filter(rec, decl)


# ---------------------------------------------------------------------------------------------------------------------------------- the scratch record

PEOPLE = ["ann", "eve", "bob", "cara", "dan", "fay"]
DOCS = ["policy-document", "handbook"]
RULES = ["R1", "R2", "R3"]
OPS = ["read", "edit", "publish", "allow", "refuse", "decide", "retire", "grant", "define", "relate", "attestation", "key-bind"]
OTHER = ["P1", "rel-1", "opdef-read", "viewdef-1", "pack-terms", "space-root", "sys-clock"]
CITES = RULES + ["L4"]
THINGS = PEOPLE + [SCRATCH_BODY] + DOCS + RULES + OTHER
CLASSES = {
    "actor": {"workforce": ["ann", "eve", "bob", "cara"], "executives": ["ann", "eve"], "reviewers": ["cara"], "interns": ["dan"], "on-call": ["eve", "cara", "dan"], "auditors": ["fay"]},
    "operation": {"actor-axis": ["actor"], "ordinary-ops": ["read", "edit", "publish"], "decisions": ["allow", "refuse"], "refusals": ["refuse"], "rule-making": ["decide", "retire"],
                  "lifecycle": ["decide", "retire", "grant"], "all-operations": list(OPS)},
    "object": {"people": list(PEOPLE), "documents": list(DOCS), "rules": list(RULES), "permissions": ["P1"], "relationships": ["rel-1"], "op-definitions": ["opdef-read"],
               "view-definitions": ["viewdef-1"], "category-packs": ["pack-terms"], "info-spaces": ["space-root"], "standing-items": ["sys-clock"], "items": PEOPLE + DOCS, "workforce": ["ann", "eve", "bob", "cara"], "executives": ["ann", "eve"]},
    "cite": {"rules-cited": list(CITES)},
}
CLASSES["target"] = dict(CLASSES["object"])
LEAVES = {"actor": PEOPLE + [SCRATCH_BODY], "operation": list(OPS) + ["actor", "operation", "object"], "object": list(THINGS), "target": list(THINGS), "cite": list(CITES)}
AXES = ("actor", "operation", "object", "target", "cite")
BOXES = {      # the scratch boxes: regions of the interaction space on three axes, for the table and the tree
    "B1": {"actor": "workforce", "operation": "read", "object": "documents"},
    "B2": {"actor": "executives", "operation": "edit", "object": "policy-document"},
    "B3": {"actor": "interns", "operation": "read", "object": "handbook"},
    "B4": {"actor": "reviewers", "operation": "read", "object": "documents"},
    "B5": {"actor": "on-call", "operation": "read", "object": "documents"},
    "B6": {"actor": "executives", "operation": "read", "object": "documents"},
    "B7": {"actor": "workforce", "operation": "edit", "object": "policy-document"},
}
COLUMNS = ("actor", "operation", "object")
RULE_SCOPES = {      # the scratch rules' scope rows (a class or a thing on each axis): the rows the scope_class view reads
    "R1": {"actor": "workforce", "operation": "read", "object": "documents"},
    "R2": {"actor": "executives", "operation": "edit", "object": "policy-document"},
    "R3": {"actor": "interns", "operation": "read", "object": "handbook"},
}
VIEWERS = ("workforce", "executives", "auditors")
D1, D2, D3 = "2026-11-03", "2026-11-04", "2026-11-05"


def _ev(day, hms, actor, op, obj, target=None, cite=None):
    return (day + "T" + hms + "+00:00", actor, op, obj, obj if target is None else target, cite)


def event_rows():
    out = []
    for i, p in enumerate(PEOPLE):
        out.append(_ev(D1, "08:00:%02d" % i, SCRATCH_BODY, "define", p))
    out += [_ev(D1, "08:01:00", SCRATCH_BODY, "define", "policy-document"), _ev(D1, "08:01:10", SCRATCH_BODY, "define", "handbook")]
    out += [_ev(D1, "08:02:%02d" % (10 * i), SCRATCH_BODY, "define", r) for i, r in enumerate(RULES)]
    out += [_ev(D1, "08:%02d:00" % (10 + i), SCRATCH_BODY, "define", o) for i, o in enumerate(OTHER)]
    out += [_ev(D1, "08:30:00", "ann", "attestation", "policy-document"), _ev(D2, "07:45:00", SCRATCH_BODY, "key-bind", "ann")]
    out += [_ev(D1, "09:00:10", SCRATCH_BODY, "decide", "R1"), _ev(D1, "09:00:20", SCRATCH_BODY, "decide", "R2"), _ev(D1, "09:00:30", SCRATCH_BODY, "decide", "R3"),
            _ev(D1, "09:05:00", SCRATCH_BODY, "grant", "P1"), _ev(D1, "09:10:00", SCRATCH_BODY, "relate", "rel-1"),
            _ev(D2, "07:00:00", SCRATCH_BODY, "define", "handbook"), _ev(D2, "07:30:00", SCRATCH_BODY, "relate", "rel-1"), _ev(D2, "08:00:00", SCRATCH_BODY, "decide", "R1")]
    acts = [
        (D2, "09:15:20", "ann", "read", "policy-document", "allow", "R1"),
        (D2, "10:02:41", "bob", "read", "policy-document", "allow", "R1"),
        (D2, "11:20:09", "dan", "read", "handbook", "allow", "R3"),
        (D2, "14:47:05", "ann", "edit", "policy-document", "allow", "R2"),
        (D2, "15:30:50", "cara", "edit", "policy-document", "refuse", "L4"),
        (D3, "07:00:00", None, None, None, None, None),
        (D3, "08:30:12", "eve", "edit", "policy-document", "allow", "R2"),
        (D3, "09:12:44", "bob", "edit", "policy-document", "refuse", "L4"),
        (D3, "09:40:03", "dan", "read", "handbook", "refuse", "L4"),
        (D3, "10:05:31", "cara", "read", "policy-document", "allow", "R1"),
        (D3, "10:20:00", "eve", "publish", "handbook", "refuse", "L4"),
    ]
    for day, hms, actor, op, doc, verdict, cite in acts:
        if actor is None:
            out.append(_ev(day, hms, SCRATCH_BODY, "retire", "R3"))
            continue
        out.append(_ev(day, hms, actor, op, doc))
        h, m, s = hms.split(":")
        out.append(_ev(day, "%s:%s:%02d" % (h, m, int(s) + 2), SCRATCH_BODY, verdict, actor, doc, cite))
    return out


def title(name):
    return name.replace("-", " ").title()


def alias_of(viewer, name):
    return "%s (%s)" % (title(name), viewer)


VIEW_SPECS = [
    # name, kind, viewer, boxes, measure, shows, hides, segment
    ("V-WORKFORCE", "filter", "workforce", [{"actor": "workforce"}, {"object": "workforce", "operation": "decisions"}], 86400, "names", (), None),
    ("V-EXECUTIVES", "filter", "executives", [{"actor": "executives"}, {"object": "executives", "operation": "decisions"}], 3600, "names", (), None),
    ("V-OS", "filter", SCRATCH_BODY, [{"operation": "all-operations"}], 1, "positions", (), None),
    ("V-AUDIT-WEEK", "filter", "auditors", [{"operation": "ordinary-ops"}], 604800, "names", (), (epoch(D3 + "T00:00:00+00:00"), epoch(D3 + "T23:59:59+00:00"))),
    ("K-ACTION", "filter", "auditors", [{"operation": "edit"}], 86400, "names", (), None),
    ("K-ACTOR", "filter", "auditors", [{"actor": "interns"}], 86400, "names", (), None),
    ("K-OBJECT", "filter", "auditors", [{"object": "handbook"}], 86400, "names", (), None),
    ("K-RULE-CITED", "filter", "auditors", [{"cite": "R1"}], 86400, "names", ("actor",), None),
    ("K-REFUSED", "filter", "auditors", [{"operation": "refusals"}], 86400, "names", (), None),
    ("K-ACTOR-CLASS", "filter", "auditors", [{"actor": "on-call"}], 86400, "names", (), None),
    ("K-ITEM-KIND", "filter", "auditors", [{"object": "documents"}], 86400, "names", (), None),
    ("K-LIVENESS", "latest", "auditors", [{"operation": "lifecycle"}], 86400, "names", (), None),
    ("K-ACTIVE-RULES", "latest", "auditors", [{"object": "rules"}], 86400, "names", (), None),
    ("K-OLD-RULES", "earlier", "auditors", [{"object": "rules"}], 86400, "names", (), None),
    ("K-RULES", "filter", "auditors", [{"object": "rules"}], 86400, "names", (), None),
    ("K-RULE-CHANGING", "filter", "auditors", [{"operation": "rule-making"}], 86400, "names", (), None),
    ("K-ACTS-UNDER-RULES", "filter", "auditors", [{"operation": "ordinary-ops"}], 3600, "names", (), None),
    ("K-ACTORS", "filter", "auditors", [{"object": "people", "operation": "define"}], 86400, "names", (), None),
    ("K-RESOURCES", "filter", "auditors", [{"object": "documents", "operation": "define"}], 86400, "names", (), None),
    ("K-ITEMS", "filter", "auditors", [{"object": "items", "operation": "define"}], 86400, "names", (), None),
    ("K-ACTIVE-ITEMS", "latest", "auditors", [{"object": "items", "operation": "define"}], 86400, "names", (), None),
    ("K-OLD-ITEMS", "earlier", "auditors", [{"object": "items", "operation": "define"}], 86400, "names", (), None),
    ("K-PERMISSIONS", "filter", "auditors", [{"object": "permissions"}], 86400, "names", (), None),
    ("K-RELATIONSHIPS", "filter", "auditors", [{"object": "relationships"}], 86400, "names", (), None),
    ("K-OLD-RELATIONSHIPS", "earlier", "auditors", [{"object": "relationships"}], 86400, "names", (), None),
    ("K-OP-DEFINITIONS", "filter", "auditors", [{"object": "op-definitions"}], 86400, "names", (), None),
    ("K-VIEW-DEFINITIONS", "filter", "auditors", [{"object": "view-definitions"}], 86400, "names", (), None),
    # the three that were KEY lines (mtr :9521): the union of two regions, a rule's scope class from the scope rows, and the kinds a payload names
    ("K-COMPOSITE", "filter", "auditors", [], 86400, "names", (), None),
    ("K-SCOPE-CLASS", "filter", "auditors", [{"operation": "actor-axis", "object": "rules"}], 86400, "names", (), None),
    ("K-PAYLOAD-CATEGORY-PACK", "filter", "auditors", [{"object": "category-packs", "operation": "define"}], 86400, "names", (), None),
    ("K-PAYLOAD-INFO-SPACE", "filter", "auditors", [{"object": "info-spaces", "operation": "define"}], 86400, "names", (), None),
    ("K-PAYLOAD-STANDING-ITEM", "filter", "auditors", [{"object": "standing-items", "operation": "define"}], 86400, "names", (), None),
    ("K-PAYLOAD-ATTESTATION", "filter", "auditors", [{"operation": "attestation"}], 86400, "names", (), None),
    ("K-PAYLOAD-KEY-BIND", "filter", "auditors", [{"operation": "key-bind"}], 86400, "names", (), None),
]
SPEC_EXTRAS = {"K-COMPOSITE": {"unions": ["K-RULES", "K-ACTORS"]}, "K-SCOPE-CLASS": {"source": "scope"}}
PROJECTION_SPECS = [
    ("T-TABLE", "table", "auditors", ["B1", "B2", "B3", "B4", "B5", "B6", "B7"], ["boxes"], ["nesting", "touching", "overlap"]),
    ("T-TREE", "tree", "auditors", ["B1", "B2", "B3", "B4", "B6", "B7"], ["boxes", "nesting"], ["touching", "overlap", "multi-parent"]),
]
# the old kernel's kinds (src/awigos/kernel/views.py, read by ast, never imported): each a view of the set or a KEY line with its reason
KIND_MAP = [
    ("VIEW_FILTER_DIMENSIONS", "action", "K-ACTION", None),
    ("VIEW_FILTER_DIMENSIONS", "actor", "K-ACTOR", None),
    ("VIEW_FILTER_DIMENSIONS", "object", "K-OBJECT", None),
    ("VIEW_FILTER_DIMENSIONS", "rule_cited", "K-RULE-CITED", None),
    ("VIEW_FILTER_DIMENSIONS", "refused", "K-REFUSED", None),
    ("VIEW_FILTER_DIMENSIONS", "payload_kind", "K-OP-DEFINITIONS+K-VIEW-DEFINITIONS+K-PERMISSIONS+K-RULES+K-PAYLOAD-CATEGORY-PACK+K-PAYLOAD-INFO-SPACE+K-PAYLOAD-STANDING-ITEM+K-PAYLOAD-ATTESTATION+K-PAYLOAD-KEY-BIND",
     "LEFT: seam_act_definition and incarnation_act_definition (see PAYLOAD-KINDS.tsv): same action and same name shape as `rule`, told apart only by the payload's own format, a point on the gradient read through its declared reader, not a class of the thing written"),
    ("DERIVE_DIMENSIONS", "actor_class", "K-ACTOR-CLASS", None),
    ("DERIVE_DIMENSIONS", "scope_class", "K-SCOPE-CLASS", None),
    ("DERIVE_DIMENSIONS", "item_kind", "K-ITEM-KIND", None),
    ("DERIVE_DIMENSIONS", "liveness", "K-LIVENESS", None),
    ("DERIVE_DIMENSIONS", "tree_kind", "T-TREE", None),
    ("FOLD_NAMES", "active_rules", "K-ACTIVE-RULES", None),
    ("FOLD_NAMES", "actors", "K-ACTORS", None),
    ("FOLD_NAMES", "resources", "K-RESOURCES", None),
    ("FOLD_NAMES", "permissions", "K-PERMISSIONS", None),
    ("FOLD_NAMES", "relationships", "K-RELATIONSHIPS", None),
    ("FOLD_NAMES", "op_definitions", "K-OP-DEFINITIONS", None),
    ("FOLD_NAMES", "view_definitions", "K-VIEW-DEFINITIONS", None),
    ("FOLD_NAMES", "old_rules", "K-OLD-RULES", None),
    ("FOLD_NAMES", "old_items", "K-OLD-ITEMS", None),
    ("FOLD_NAMES", "old_relationships", "K-OLD-RELATIONSHIPS", None),
    ("FOLD_NAMES", "rule_changing_acts", "K-RULE-CHANGING", None),
    ("FOLD_NAMES", "acts_under_rules", "K-ACTS-UNDER-RULES", None),
    ("FOLD_NAMES", "rules", "K-RULES", None),
    ("FOLD_NAMES", "items", "K-ITEMS", None),
    ("FOLD_NAMES", "active_items", "K-ACTIVE-ITEMS", None),
    ("FOLD_NAMES", "static_composite", "K-COMPOSITE", None),
]


def author_labels(kind, viewer, measure, shows, hides):
    """The preserves and loses rows a view's author writes for a filter-kind view (the check measures them; it never reads this function)."""
    fields = [f for f in FIELD_LABELS if not (f == "row-id" and shows != "positions") and f not in hides]
    preserves = list(COMMON_LABELS) + fields
    loses = [f for f in ("row-id",) + THING_FIELDS if f not in fields]
    if measure > 1:
        loses.append("time-finer-than-measure")
    if kind in ("latest", COMPOSITE):
        loses.append("earlier-rows")
    if kind == "earlier":
        loses.append("later-rows")
    return preserves, loses


def scratch_rows(drop=None, extra=None):
    """The rows of the scratch record. drop: a predicate on a (view, act, extra) triple removing a declaration row (a plant); extra: rows appended before the events."""
    C = CREATOR
    rows = [{"actor": C, "action": CREATE, "object": s} for s in rs.vw.SEEDS[:2]]
    # NOTE[VE4] the oath row takes the place of the third seed's birth (the scratch set never uses that seed), so the row count and every id of the scratch set stay what they were: the creator's act that ends installation, object the recording office (it is born by this row), target the body that takes it (the copy's oath row also carries the block's hash as the object's detail; the reader reads either form)
    rows.append({"actor": C, "action": CREATE, "object": OFFICE, "target": SCRATCH_BODY})
    rows += [{"actor": C, "action": CREATE, "object": a} for a in rs.ACTS + DECL_ACTS]
    names = []

    def add(n):
        if n not in names:
            names.append(n)
    for ax in AXES:
        for t in list(CLASSES.get(ax, {})) + LEAVES.get(ax, []):
            add(t)
    for b in BOXES:
        add(b)
    for spec in VIEW_SPECS:
        add(spec[0])
    for spec in PROJECTION_SPECS:
        add(spec[0])
    for n in ("define", "relate"):
        add(n)
    rows += [{"actor": C, "action": CREATE, "object": n} for n in names]
    for ax in AXES:
        for cls, members in CLASSES.get(ax, {}).items():
            region = rs.region_name(ax, cls)
            rows.append({"actor": C, "action": line_form.Detailed(rs.REGION, ax), "object": region, "target": cls})
            # NOTE[VE4] a class also holds each other class of the axis whose members all lie inside it (a nested class is a member of its parent's region, design/79 5.0: a class is itself a thing)
            nested = [c for c, ms in CLASSES[ax].items() if c != cls and set(ms) < set(members)]
            rows += [{"actor": C, "action": line_form.Detailed(rs.HOLDS, ax), "object": m, "target": region} for m in [cls] + nested + members]
        for t in LEAVES.get(ax, []):
            region = rs.region_name(ax, t)
            rows.append({"actor": C, "action": line_form.Detailed(rs.REGION, ax), "object": region, "target": t})
            rows.append({"actor": C, "action": line_form.Detailed(rs.HOLDS, ax), "object": t, "target": region})
    for b, sc in list(BOXES.items()) + list(RULE_SCOPES.items()):
        rows += [{"actor": C, "action": line_form.Detailed(SCOPE, ax), "object": b, "target": sc[ax]} for ax in COLUMNS]
    for v in VIEWERS:
        for n in sorted(set(names) | {CREATOR}):       # NOTE[VE4] the creator is aliased too: a scope row's actor is the creator
            rows.append({"actor": C, "action": line_form.Detailed(ALIAS, v), "object": n, "payload": {"name": alias_of(v, n)}})

    def decl_row(view, act, extra_text, target=None, payload=None):
        if drop is not None and drop(view, act, extra_text):
            return
        r = {"actor": C, "action": line_form.Detailed(act, extra_text), "object": view}
        if target is not None:
            r["target"] = target
        if payload is not None:
            r["payload"] = payload
        rows.append(r)
    for name, kind, viewer, boxes, m, shows, hides, seg in VIEW_SPECS:
        decl_row(name, V_KIND, kind)
        decl_row(name, V_FOR, "viewer", target=viewer)
        decl_row(name, V_MEASURE, str(m))
        decl_row(name, V_SHOWS, shows)
        for u in SPEC_EXTRAS.get(name, {}).get("unions", ()):
            decl_row(name, V_UNION, "view", target=u)
        if "source" in SPEC_EXTRAS.get(name, {}):
            decl_row(name, V_SOURCE, SPEC_EXTRAS[name]["source"])
        for h in hides:
            decl_row(name, V_HIDES, h)
        for i, bx in enumerate(boxes, 1):
            for ax, cls in bx.items():
                decl_row(name, V_REGION, ax, target=cls, payload={"box": str(i)})
        if seg is not None:
            decl_row(name, V_SEGMENT, "time", payload={"box": "1", "lo": seg[0], "hi": seg[1]})
        pres, loss = author_labels(kind, viewer, m, shows, hides)
        for lab in pres:
            decl_row(name, V_PRESERVES, lab)
        for lab in loss:
            decl_row(name, V_LOSES, lab)
    for name, kind, viewer, of, pres, loss in PROJECTION_SPECS:
        decl_row(name, V_KIND, kind)
        decl_row(name, V_FOR, "viewer", target=viewer)
        for b in of:
            decl_row(name, V_OF, "box", target=b)
        for ax in COLUMNS:
            decl_row(name, V_COLUMN, ax)
        for lab in pres:
            decl_row(name, V_PRESERVES, lab)
        for lab in loss:
            decl_row(name, V_LOSES, lab)
    rows += list(extra or [])
    times = []
    for t, actor, op, obj, target, cite in event_rows():
        r = {"actor": actor, "action": op, "object": obj, "target": target}
        if cite:
            r["rule_cited"] = cite
        rows.append(r)
        times.append(t)
    return rows, times


def encode_scratch(rows, times):
    table = line_form.names_to_ids(rows)
    table.require_all_born()
    ev = len(times)
    lines = []
    for i, r in enumerate(rows):
        t = TIME if i < len(rows) - ev else times[i - (len(rows) - ev)]
        lines.append(line_form.encode_row(r, table, [t, t, t]))
    return table, lines


def scratch_record(drop=None, extra=None):
    rows, times = scratch_rows(drop, extra)
    table, lines = encode_scratch(rows, times)
    return Record(lines, table)


# ---------------------------------------------------------------------------------------------------------------------------------- the old kinds

def _kc():
    """AWIG-SW6E BUILD 3A PART 2: the kept-table reader, one instance under the one name."""
    mod = sys.modules.get(KC_NAME)
    if mod is None:
        spec = importlib.util.spec_from_file_location(KC_NAME, os.path.join(HERE, "kept_old_code.py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[KC_NAME] = mod
        spec.loader.exec_module(mod)
    return mod


def old_kinds(path=None):
    """{group: names} of the old kernel's view kinds. With no path, THE KEPT TABLE answers (made once from the old views module by tools/constitution/make_kept_old_code.py; each line cites the old file and line); a path named is read by ast from that source text. The module is never imported."""
    if path is None:
        kc = _kc()
        return dict((k, tuple(a)) for k, a, _c in kc.of_kind(kc.load(kc.VIEWS), "old_kind"))
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    want = ("VIEW_FILTER_DIMENSIONS", "DERIVE_DIMENSIONS", "FOLD_NAMES")
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in want:
            out[node.targets[0].id] = tuple(ast.literal_eval(node.value))
    return out


def key_views(rec=None, path=None):
    """-> (rows [(group, kind, view or '', reason)], findings). Each old kind is a view of the set or a KEY line with its reason; none is missing. A view may carry a LEFT note (the values of the kind that no view reads)."""
    rec = rec or scratch_record()
    old = old_kinds(path)
    findings, rows = [], []
    mapped = dict(((g, n), (v, r)) for g, n, v, r in KIND_MAP)
    for g, names in old.items():
        for n in names:
            if (g, n) not in mapped:
                findings.append("the old kind %s.%s is neither a view nor a KEY line" % (g, n))
                continue
            v, r = mapped[(g, n)]
            if v is None and not r:
                findings.append("the KEY line of %s.%s has no reason" % (g, n))
            if v is not None:
                descs = []
                for one in v.split("+"):
                    if one not in rec.raw:
                        findings.append("the view %s named for %s.%s is no view of the set" % (one, g, n))
                        continue
                    raw = rec.raw[one]
                    descs.append("%s%s%s" % (raw["kind"], (" of " + " + ".join("{" + ", ".join("%s: %s" % kv for kv in bx.items()) + "}" for bx in raw["boxes"].values())) if raw["boxes"] else (" of boxes " + ", ".join(raw["of"]) if raw["of"] else " of the union of " + ", ".join(raw["unions"])),
                                            " (source: scope rows)" if raw["source"] == "scope" else ""))
                r = ((r + "; ") if r else "") + (descs[0] if len(descs) == 1 else "%d views" % len(descs))
            rows.append((g, n, v or "", r or ""))
    for (g, n) in mapped:
        if n not in old.get(g, ()):
            findings.append("%s.%s is no kind of the old module" % (g, n))
    if sum(1 for r in rows if not r[2]) * 2 > len(rows):
        findings.append("more than half of the old kinds are KEY lines: STOP (c)")
    return rows, findings


def keys_tsv(rows):
    out = "group\tkind\tstatus\tview\treason\n"
    for g, n, v, r in rows:
        status = "KEY" if not v else ("VIEW+LEFT" if r.startswith("LEFT") else "VIEW")
        out += "%s\t%s\t%s\t%s\t%s\n" % (g, n, status, v or "-", r)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the union of two regions, and the old values of the payload kind

PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD_PATH = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
# NOTE[VE4] each old value of a payload's `kind` (the old record's own word for what a row writes): read as the kind of the thing written (item_kind's filter, W12), or LEFT when it is a payload FORMAT
PAYLOAD_MAP = {
    "op_definition": ("K-OP-DEFINITIONS", None),
    "view_definition": ("K-VIEW-DEFINITIONS", None),
    "grant": ("K-PERMISSIONS", None),
    "rule": ("K-RULES", None),
    "category_pack": ("K-PAYLOAD-CATEGORY-PACK", None),
    "info_space": ("K-PAYLOAD-INFO-SPACE", None),
    "standing_item": ("K-PAYLOAD-STANDING-ITEM", None),
    "attestation": ("K-PAYLOAD-ATTESTATION", None),
    "key-bind": ("K-PAYLOAD-KEY-BIND", None),
    "seam_act_definition": (None, "LEFT: written by the same action (CREATE-RULE) under the same name shape as `rule`; told apart from it only by the payload's own keys (seam_kind, label, meaning), a payload format, which is a point on the gradient (A02) read through its declared reader, not a class of the thing written"),
    "incarnation_act_definition": (None, "LEFT: written by the same action (CREATE-RULE) under the same name shape as `rule`; told apart from it only by the payload's own keys (act, declaration_fields, openings), a payload format, which is a point on the gradient (A02) read through its declared reader, not a class of the thing written"),
}


def payload_census(pack_path=PACK_PATH, held_path=HELD_PATH):
    """-> {value: {"pack": n, "held": n, "pairs": {(action, name prefix): n}, "keys": sorted payload keys of the first row}}: every old row with a payload `kind`, found by walking the founding pack (read only) and, when the file is there, the held world."""
    out = {}

    def prefix(o):
        m = re.match(r"^([a-z]+):", str(o))
        return m.group(1) + ":" if m else "(none)"

    def walk(o, where):
        if isinstance(o, dict):
            pl = o.get("payload")
            if isinstance(pl, dict) and "kind" in pl:
                e = out.setdefault(str(pl["kind"]), {"pack": 0, "held": 0, "pairs": {}, "keys": sorted(pl)})
                e[where] += 1
                pr = (str(o.get("action")), prefix(o.get("object")))
                e["pairs"][pr] = e["pairs"].get(pr, 0) + 1
            for v in o.values():
                walk(v, where)
        elif isinstance(o, list):
            for x in o:
                walk(x, where)
    with open(pack_path, encoding="utf-8") as fh:
        walk(json.load(fh)["steps"], "pack")
    if held_path and os.path.exists(held_path):
        with open(held_path, encoding="utf-8") as fh:
            for ln in fh:
                walk(json.loads(ln), "held")
    return out


def payload_findings(census, rec=None, strict=None):
    """The checks on the old values: each is a view of the set or LEFT with its reason; a value read as a view has a (action, name prefix) pair no other value shares, or is named by its own action, or is `rule`; a LEFT value shares its pair with `rule`."""
    rec = rec or scratch_record()
    strict = os.path.exists(HELD_PATH) if strict is None else strict
    findings = []
    for v, e in census.items():
        if v not in PAYLOAD_MAP:
            findings.append("the old payload kind %r has no line in the map" % v)
            continue
        view, reason = PAYLOAD_MAP[v]
        if view is None:
            if not reason:
                findings.append("the LEFT value %s has no reason" % v)
            if not (set(e["pairs"]) & set(census.get("rule", {"pairs": {}})["pairs"])):
                findings.append("the LEFT value %s does not share its action and name shape with `rule`" % v)
        else:
            if view not in rec.raw:
                findings.append("the view %s for %s is no view of the set" % (view, v))
            others = set(pr for w, f in census.items() if w != v for pr in f["pairs"])
            ownact = all(a == v for a, _ in e["pairs"])
            unique = not (set(e["pairs"]) & others and any(p[1] == "(none)" for p in e["pairs"]))
            if v != "rule" and not (ownact or (unique and all(p[1] != "(none)" for p in e["pairs"]))):
                findings.append("the value %s is read as a kind of thing written but its action and name shape are shared with another value" % v)
    for v in PAYLOAD_MAP:
        if v not in census and census and strict:       # a value only the held world carries is not asked of a machine that does not hold that file
            findings.append("the map names %s, which no old row carries" % v)
    return findings


def payload_tsv(census):
    out = "value\tin pack\tin held world\taction and name shape\tstatus\tview or reason\n"
    for v in sorted(census):
        e = census[v]
        view, reason = PAYLOAD_MAP.get(v, (None, "NOT IN THE MAP"))
        pairs = "; ".join("%s %s x%d" % (a, pr, n) for (a, pr), n in sorted(e["pairs"].items()))
        out += "%s\t%d\t%d\t%s\t%s\t%s\n" % (v, e["pack"], e["held"], pairs, "VIEW" if view else "LEFT", view or reason)
    return out


def composite_check(rec, view="K-COMPOSITE", parts=None, decl=None):
    """The rows of a view that unions two views are the union of the rows of the two, found apart: -> (ok, held positions, wanted positions)."""
    decl = decl or rec.declaration(view)
    parts = parts if parts is not None else rec.raw[view]["unions"]
    got = [r["pos"] for r in select(rec, decl)]
    want = sorted(set(r["pos"] for u in parts for r in shown_rows_scan(rec, rec.declaration(u))))        # NOTE[VE4-R5] the SHOWN rows of each part (its own kind applied), found by the scan
    return got == want and got == [r["pos"] for r in select_scan(rec, decl)], got, want


# ---------------------------------------------------------------------------------------------------------------------------------- the rule rows of the candidate copy (build RG1's output)

def read_candidate(d):
    """-> (lines, names): the row lines and [(id, name)] of a candidate folder (candidate-founding.lines, candidate-names.tsv)."""
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(True)
    names = []
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8", newline="") as fh:
        for ln in fh.read().splitlines():
            if ln:
                i, _, n = ln.partition("\t")
                names.append((i, n))
    return lines, names


def _is_json_object(text):
    try:
        return isinstance(json.loads(text), dict)
    except ValueError:
        return False


def alias_texts(pos_of, text_of, things):
    """{thing key: alias text}: the thing's own entry of the names table; a text two things share keeps the first and the later ones take ' (n)'. (NOTE[SW6E-VN1] moved here from declared_in_record.py; that module imports it.)"""
    used, out = {}, {}
    for k in sorted(things, key=lambda k: pos_of[k]):
        t = text_of[pos_of[k]]
        n = used.get(t, 0) + 1
        used[t] = n
        out[k] = t if n == 1 else "%s (%d)" % (t, n)
    return out


def blob_carriers(lines, table, blobs):
    """{blob thing: (carrier thing, parameter name, line)}: the FIRST row (by line) that holds the blob's id as the value of a parameter in the detail of its object or target (`<parameter id>-<blob id>`), read from the record's rows: the record's own name for a blob is its carrier and parameter
    (mtr :9817 (3); the case: the blob z.zE is carried by ROOT-NEG-5 as its enforced_by, copy line 3797). (NOTE[SW6E-VN1] moved here from declared_in_record.py.)"""
    ids = dict((table.id_of(b), b) for b in blobs if b in table.births)
    out = {}
    for pos, ln in enumerate(lines, 1):
        head, _, _ = ln.rstrip("\n").partition("\t")
        row = line_form.decode_line(head + "\n", table)[0]
        for col in ("object", "target"):
            v = row.get(col)
            if isinstance(v, line_form.Detailed) and isinstance(v.extra, str) and isinstance(v.value, str):
                left, sep, right = v.extra.partition("-")
                if sep and right in ids and ids[right] not in out:
                    try:
                        param = table.names.get(line_form.parse_id(left), left)
                    except line_form.LineFormRefused:
                        param = left
                    out[ids[right]] = (v.value, param, pos)
    return out


def carrier_texts(carriers, text_of_name, depth=3):
    """{blob thing: 'the <parameter> of <carrier>'} with the carrier named by the record's name for it (a carrier that is itself a blob is named by its own carrier, to `depth`). (NOTE[SW6E-VN1] moved here from declared_in_record.py.)"""
    out = {}

    def name(t, d):
        if t in carriers and d > 0 and t.startswith("blob:"):
            c, p, _ = carriers[t]
            return "the %s of %s" % (p, name(c, d - 1))
        return text_of_name(t)
    for b, (c, p, _) in carriers.items():
        out[b] = "the %s of %s" % (p, name(c, depth))
    return out


def things_named(lines, table, pos_of, text_of, things):
    """{thing: its name} for the things given, THE ONE READING a view names a thing by (NOTE[SW6E-VN1]): a thing's text is the names table's text of its position; a blob's text is 'the <parameter> of <carrier>' (a blob no row carries is left unnamed);
    a text two things share keeps the first by position and the later ones take ' (n)'. The same for every viewer class."""
    text_of = dict(text_of)
    blob_things = sorted(k for k in things if k.startswith("blob:"))
    carriers = blob_carriers(lines, table, blob_things)
    ctext = carrier_texts(carriers, lambda t: text_of.get(pos_of.get(t), t))
    unnamed = set(b for b in blob_things if b not in ctext)
    for b, t in ctext.items():
        text_of[pos_of[b]] = t
    return alias_texts(pos_of, text_of, set(things) - unnamed)


def blob_text(blobs, h):
    """The text of the blob whose sha256 is the hex `h`: the file blobs/<h> of the content store, its bytes checked against the hash, read as UTF-8. Refused by name when there is no content store, the file is missing or its bytes are not the hash's."""
    if not blobs:
        raise ViewRefused("blob-missing", "no content store is given, so the blob %s cannot be read" % h, [h])
    try:
        with open(os.path.join(blobs, h), "rb") as fh:
            raw = fh.read()
    except OSError:
        raise ViewRefused("blob-missing", "the content store holds no blob %s" % h, [h])
    if hashlib.sha256(raw).hexdigest() != h:
        raise ViewRefused("blob-hash-mismatch", "the bytes of blob %s are not the bytes its name hashes" % h, [h])
    try:
        return raw.decode("utf-8")
    except ValueError:
        raise ViewRefused("blob-not-text", "blob %s is not UTF-8 text" % h, [h])


def blob_object(blobs, ref):
    """The JSON object a hash reference 'sha256:<hex>' stands for: the file blobs/<hex> of the content store, its bytes checked against the hash, read as one JSON object. Refused by name when the file is missing, the bytes are not the hash's, or the content is no object."""
    h = ref[len("sha256:"):]
    path = os.path.join(blobs, h)
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        raise ViewRefused("blob-missing", "the content store holds no blob %s" % h, [h])
    if hashlib.sha256(raw).hexdigest() != h:
        raise ViewRefused("blob-hash-mismatch", "the bytes of blob %s are not the bytes its name hashes" % h, [h])
    try:
        obj = json.loads(raw.decode("utf-8"))
    except ValueError:
        obj = None
    if not isinstance(obj, dict) or not obj:
        raise ViewRefused("blob-not-an-object", "blob %s is not one JSON object" % h, [h])
    return obj


def readable_lines(lines, table, blobs=None):
    """The lines as the reader reads them: a payload that is a hash reference on an alias row or a declaration row is replaced by the content of its blob (read by its hash from the content store in `blobs`); the payload of any other row, when it is no JSON object, is left off (a reference no region reads). A line with no payload, or with a JSON object, is as it was."""
    out = []
    for ln in lines:
        head, tab, pay = ln.rstrip("\n").partition("\t")
        if not tab or _is_json_object(pay):
            out.append(ln)
            continue
        text = None
        if blobs and pay.startswith("sha256:"):
            pieces = head.split(" ")
            base = pieces[1].partition(":")[0]
            try:
                name = table.names.get(line_form.parse_id(base))
            except line_form.LineFormRefused:
                name = None
            if name == CREATE_VIEW and ":" in pieces[2]:          # NOTE[VE4-R3] the new form: the declaration word rides the object's detail, so its payload is read by the word there
                left = pieces[2].partition(":")[2].partition("-")[0]
                try:
                    name = table.names.get(line_form.parse_id(left), left)
                except line_form.LineFormRefused:
                    name = left
            if name == ALIAS or name in VIEW_ACTS:
                text = json.dumps(blob_object(blobs, pay), separators=(",", ":"), ensure_ascii=False)
        out.append(head + ("\t" + text if text is not None else "") + "\n")
    return out


def candidate_table(names):
    """The names table of a candidate. A name held twice keeps its first birth; the second is written name#id so no thing is lost (the candidate holds five such names, RG1's RESOLVE.tsv)."""
    births, families = {}, {}
    names = list(names)
    first = BR.first_births([n for _, n in names])          # NOTE[SW6E-M1B] the births module's first birth of each name: the later rows of a name are the held-twice ones
    for k, (i, n) in enumerate(names):
        key = n if first[n] == k else "%s#%s" % (n, i)
        family, births[key] = line_form.parse_family(i)
        if family != line_form.ID_FAMILY:
            families[key] = family
    return line_form.NameTable(births, {}, [], [], families)


def extend_lines(lines, table, rows, when="2026-11-02T00:00:00+00:00"):
    """A list of lines with the rows given added after the last, in memory only (nothing is written): the names the rows use that the table does not hold are born first by one row each (placed at the next positions). -> (lines, table)."""
    new = list(BR.first_births(n for r in rows for _, n in line_form.row_names(r) if n not in table.births))          # NOTE[SW6E-M1B] each name the table does not hold, once, in the rows' order: the births module's first births
    table2 = table.supplemented(dict((n, BR.position(len(lines) + k)) for k, n in enumerate(new)))          # NOTE[SW6E-M1B] born at the next places: the births module's position of each new row
    maker = table.names[1]
    act0 = next(n for n in ("CREATE-INFO", "CREATE-OP", CREATE) if n in table.births)
    out = list(lines) + [line_form.encode_row({"actor": maker, "action": act0, "object": n}, table2, [when] * 3) for n in new]
    out += [line_form.encode_row(r, table2, [when] * 3) for r in rows]
    return out, table2


def axes_are_ids(lines, table):
    """True when the region rows of the lines write their axis as an id (the candidate does), False when they write its name (the scratch record does)."""
    for ln in lines:
        piece = ln.split(" ")[1]
        if ":" in piece:
            base, extra = piece.split(":", 1)
            try:
                if table.names.get(line_form.parse_id(base)) == rs.REGION:
                    return extra.startswith(line_form.ID_FAMILIES)
            except line_form.LineFormRefused:
                continue
    return False


def oath_form(row):
    """NOTE[VE4-R4] mtr :9827 section 2: True when a decoded row is of the oath row's form: the action a birth act of the record (the creation acts start with the word create in either case: create in the scratch record, CREATE-INFO in the copy) and not the declaration act CREATE-VIEW; the object the recording office,
    with or without the block's hash as its detail; the target a body. The oath row is the FIRST such row (Record.cut): OR1 writes the one row at the cut (tools/refound/oath_row.py check_one_row: one row, a birth act, the target the body), and the record's own cut is the first row of the office
    (tools/foundation/row_check.py region_inforce_first). A CREATE-VIEW alias row of the office (a viewer as target) or a later row of the office is an alias or an event and is never the oath."""
    act, obj = row.get("action"), row.get("object")
    thing = obj.value if isinstance(obj, line_form.Detailed) else obj
    return thing == OFFICE and isinstance(row.get("target"), str) and isinstance(act, str) and act.lower().startswith(CREATE) and act != CREATE_VIEW


def os_body_of(lines, table):
    """The body that takes the recording office, read from the oath row of the lines (oath_form: the first row of a birth act, object the office, target the body); None when no row is an oath."""
    if OFFICE not in table.births:
        return None
    ident = table.id_of(OFFICE)
    for ln in lines:
        pieces = ln.split("\t", 1)[0].split(" ")
        if len(pieces) > 3 and pieces[3] != line_form.EMPTY and (pieces[2] == ident or pieces[2].startswith(ident + ":")):
            row, _, _ = line_form.decode_line(ln, table)
            if oath_form(row):
                return row["target"]
    return None


def scope_class_rows(table, maker, body, ids=True):
    """The rows that declare the scope_class view over a candidate: a class of the operation axis holding the actor axis (the scope rows write the axis in the operation place), and the view's own declaration rows (positions, exact time, the OS's view)."""
    op_ax = table.id_of("operation") if ids else "operation"
    rows = []
    for cls, members in (("actor-axis", ["actor-axis", "actor"]), ("actor", ["actor"])):
        reg = rs.region_name(op_ax, cls)
        rows.append({"actor": maker, "action": line_form.Detailed(rs.REGION, op_ax), "object": reg, "target": cls})
        rows += [{"actor": maker, "action": line_form.Detailed(rs.HOLDS, op_ax), "object": m, "target": reg} for m in members]
    v = "K-SCOPE-CLASS-CANDIDATE"
    pres, loss = author_labels("filter", body, 1, "positions", ())
    d = lambda act, extra, target=None, payload=None: dict({"actor": maker, "action": line_form.Detailed(act, extra), "object": v}, **dict(([("target", target)] if target else []) + ([("payload", payload)] if payload else [])))
    rows += [d(V_KIND, "filter"), d(V_FOR, "viewer", body), d(V_MEASURE, "1"), d(V_SHOWS, "positions"), d(V_SOURCE, "scope"), d(V_REGION, "operation", "actor-axis", {"box": "1"})]
    rows += [d(V_PRESERVES, lab) for lab in pres] + [d(V_LOSES, lab) for lab in loss]
    return v, rows


def candidate_record(d):
    """-> (Record over the candidate copy with the scope_class view's rows added in memory, view name)."""
    lines, names = read_candidate(d)
    table = candidate_table(names)
    lines = readable_lines(lines, table, os.path.join(d, "blobs"))            # NOTE[VE4] a candidate row's payload is a reference to a blob; an alias or a declaration row's is read by its hash, any other no region reads, so the reader reads that row's pieces and not the reference
    maker = table.names[1]
    ids = axes_are_ids(lines, table)
    body = os_body_of(lines, table)
    if body is None:
        raise ViewRefused(OS_ONLY, "the record holds no oath row, so no body holds the recording office and no view may show ids or exact times", [])
    v, rows = scope_class_rows(table, maker, body, ids)
    lines2, table2 = extend_lines(lines, table, rows)
    key = dict((ax, table.id_of(ax)) for ax in EVENT_AXES if ax in table.births) if ids else {}
    return Record(lines2, table2, axis_key=key), v


def scope_class_report(d):
    """The text of SCOPE-CLASS-CANDIDATE.txt: the scope_class view over the rule rows of a candidate copy, what comes back, what is lost, and the old kernel's values beside the new."""
    rec, v = candidate_record(d)
    decl = rec.declaration(v)
    res = verify(rec, decl)
    rows = reduce_rows(decl, select(rec, decl))
    rules = sorted(set(r["object"] for r in rows))
    classes = {}
    for r in rows:
        classes.setdefault(r["target"], set()).add(r["object"])
    by_axis = {}
    for r in rec.scope_events:
        by_axis[r["operation"]] = by_axis.get(r["operation"], 0) + 1
    out = ["# AWIG-VE4 the scope_class view over the rule rows of a candidate copy (RG1's output; the view's own rows added in memory, nothing written)",
           "candidate lines: %d (the view's rows are the last %d); scope rows by axis: %s" % (len(rec.lines), len(rec.lines) - len(read_candidate(d)[0]), ", ".join("%s %d" % kv for kv in sorted(by_axis.items()))),
           "view %s: kind=%s viewer=%s measure=%d shows=%s source=%s" % (v, decl.kind, decl.viewer, decl.measure, decl.shows, decl.source),
           "rows held (scope rows on the actor axis): %d; rules named: %d; distinct actor classes named: %d" % (len(rows), len(rules), len(classes)),
           "preserves: %s" % ", ".join(decl.preserves), "loses: %s" % (", ".join(decl.loses) or "none"),
           "recovered from the output: %s" % ", ".join(res["recovered"]),
           "measured losses: %s | declared: %s | %s" % (", ".join(res["measured"]) or "none", ", ".join(res["declared"]) or "none", "GREEN" if not res["findings"] else "RED " + "; ".join(res["findings"])),
           "largest classes (class id: rules): " + ", ".join("%s: %d" % (c, len(rs_)) for c, rs_ in sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:8]),
           "first 12 output lines (row id, time, actor, axis, rule, class, rule cited):"]
    out += ["  | " + ln for ln in res["lines"][:12]]
    old = {}
    with open(PACK_PATH, encoding="utf-8") as fh:
        pack = json.load(fh)

    def walk(o):
        if isinstance(o, dict):
            for k, val in o.items():
                if k == "scope" and isinstance(val, str):
                    c = val.split(":", 1)[1] if val.startswith("class:") else "all"
                    old[c] = old.get(c, 0) + 1
                walk(val)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(pack["steps"])
    out.append("OLD (the founding pack, the old kernel's _scope_class): %s scope strings, class read as: %s" % (sum(old.values()), ", ".join("%s x%d" % kv for kv in sorted(old.items()))))
    out.append("NEW: every rule names its actor class on its scope rows (an axis left out never reads 'any'): %d rules, %d classes; the old value `all` is no value of the new view" % (len(rules), len(classes)))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- the evidence and the checks

def views_shown(rec=None):
    """VIEWS-SHOWN.txt: every view of the scratch set, its declaration, its output, what comes back and what does not."""
    rec = rec or scratch_record()
    out = ["# AWIG-VE4 the reader over the scratch record (%d lines, %d event rows); each view: declaration, output, recovered, measured losses" % (len(rec.lines), len(rec.events))]
    for v in rec.view_order:
        d = rec.declaration(v)
        res = verify(rec, d)
        out.append("")
        out.append("== %s kind=%s viewer=%s%s" % (v, d.kind, d.viewer, (" measure=%d shows=%s" % (d.measure, d.shows)) if d.kind in FILTER_KINDS else " columns=%s" % ",".join(d.columns)))
        out.append("   preserves: %s" % ", ".join(d.preserves))
        out.append("   loses:     %s" % ", ".join(d.loses))
        out.append("   output (%d lines):" % len(res["lines"]))
        out += ["     | " + ln for ln in res["lines"]]
        out.append("   recovered from the output: %s" % ", ".join(res["recovered"]))
        out.append("   measured losses: %s | declared: %s | %s" % (", ".join(res["measured"]) or "none", ", ".join(res["declared"]) or "none", "GREEN" if not res["findings"] else "RED " + "; ".join(res["findings"])))
    return "\n".join(out) + "\n"


def check_all(rec=None):
    """-> [(id, ok, text)] the checks A2 (i) to (vi)."""
    rec = rec or scratch_record()
    res = []
    first = {}
    for v in rec.view_order:
        first[v] = verify(rec, v)
    bad = dict((v, r["findings"]) for v, r in first.items() if r["findings"])
    res.append(("A2(i,ii)", not bad, "%d views verified (selection against the plain scan, preserved recovered, losses measured); reds: %s" % (len(first), bad or "none")))
    actor_views = [v for v in rec.view_order if rec.raw[v]["kind"] in FILTER_KINDS and rec.raw[v]["viewer"] != rec.os_body]
    leaks = []
    for v in actor_views:
        d = rec.declaration(v)
        for ln in first[v]["lines"]:
            for c in ln.split("\t"):
                if re.fullmatch(line_form.ID_PATTERN, c) or c in rec.table.births:
                    leaks.append((v, c))
                if re.search(r"\d{2}:\d{2}:\d{2}", c) or (d.measure >= 3600 and re.search(r"T\d{2}:\d{2}", c)) or (d.measure >= 86400 and re.search(r"\d{4}-\d{2}-\d{2}T", c)):
                    leaks.append((v, c))
    res.append(("A2(i)", not leaks, "%d actor views hold no id and no time finer than their measure; leaks: %s" % (len(actor_views), leaks or "none")))
    twice = all(show(rec, v) == first[v]["lines"] for v in rec.view_order)
    res.append(("A2(iii)", twice and not [v for v in ("T-TABLE", "T-TREE") if first[v]["findings"]], "tree and table byte-equal on two runs: %s; measured losses tree %s table %s" % (twice, first["T-TREE"]["measured"], first["T-TABLE"]["measured"])))
    try:
        tree_parents(rec, ["B1", "B5"], COLUMNS)
        res.append(("A2(iii)b", False, "two overlapping boxes were accepted by the tree"))
    except ViewRefused as e:
        res.append(("A2(iii)b", e.name == OVERLAPPING, "two overlapping boxes refused by name: %s" % e.name))
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        src = fh.read()
    tree = ast.parse(src)
    calls = sorted(set((n.func.id if isinstance(n.func, ast.Name) else n.func.attr) for n in ast.walk(tree) if isinstance(n, ast.Call)
                       and (n.func.id if isinstance(n.func, ast.Name) else getattr(n.func, "attr", "")) in ("decide", "gate", "run_checks", "verdict_line")))
    grep = [ln for ln in src.split("\n") if re.search(r"^\s*(import|from)\b.*gate_loop|_load\(.*gate_loop|\bdecide\(|\bverdict_line\(", ln) and not ln.lstrip().startswith("#")]
    res.append(("A2(iv)", not calls and not grep, "never a decision: calls to a gate or a decision: %s; grep for an import of the loop package and for calls to its decision and verdict functions, outside comments: %s" % (calls or "none", grep or "none")))
    rows, kf = key_views(rec)
    res.append(("A2(v)", not kf, "%d old kinds: %d views of the set, %d KEY lines; findings: %s" % (len(rows), sum(1 for r in rows if r[2]), sum(1 for r in rows if not r[2]), kf or "none")))
    ok, got, want = composite_check(rec)
    res.append(("A2(vii)", ok, "the union of two regions is a region: K-COMPOSITE holds %d rows, the union of K-RULES and K-ACTORS found apart holds %d" % (len(got), len(want))))
    pc = payload_census()
    pf = payload_findings(pc, rec)
    res.append(("A2(viii)", not pf, "%d old payload kinds: %d read as views of the set, %d LEFT with their reason; findings: %s" % (len(pc), sum(1 for v in pc if PAYLOAD_MAP.get(v, (None,))[0]), sum(1 for v in pc if not PAYLOAD_MAP.get(v, (None,))[0]), pf or "none")))
    a, b = views_shown(rec), views_shown(scratch_record())
    res.append(("A2(vi)", a == b, "two runs byte-equal (%d bytes); show and verify write no file and import nothing from the loop package or src" % len(a)))
    return res


def planted(old, new, workdir):
    """A copy of this module with ONE literal line replaced (exactly once), loaded as its own module."""
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(old) == 1, "the plant site %r is found %d times" % (old, src.count(old))
    src = src.replace(old, new)
    anchor = "REPO = os.path.dirname(" + "os.path.dirname(HERE))"
    assert src.count(anchor) == 1
    src = src.replace(anchor, "REPO = %r" % REPO)
    path = os.path.join(workdir, "reader_planted.py")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)
    spec = importlib.util.spec_from_file_location("tools.constitution.reader_planted_%d" % abs(hash(old)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def plants():
    """-> [(name, red, text)]; each plant is made on a copy and the unplanted control is green."""
    out = []
    with tempfile.TemporaryDirectory() as wd:
        site = "held = any(box_holds(rec, decl, b, ev) for b in decl.box_ids)" + "  # PLANT-1-" + "SITE"
        control = planted(site, site, wd)
        crec = control.scratch_record()
        out.append(("control", not control.verify(crec, "V-WORKFORCE")["findings"], "the unplanted copy is green on V-WORKFORCE"))
        mod = planted(site, "held = True  # PLANT-1-" + "SITE", wd)
        res = mod.verify(mod.scratch_record(), "V-WORKFORCE")
        out.append(("PLANT 1", bool(res["findings"]) and any("plain scan" in f for f in res["findings"]), "a row outside the region added to the output: %s" % (res["findings"][:1],)))
    rec2 = scratch_record(drop=lambda view, act, extra: view == "V-WORKFORCE" and act == V_LOSES and extra == "row-id")
    res = verify(rec2, "V-WORKFORCE")
    out.append(("PLANT 2", any("undeclared loss: row-id" in f for f in res["findings"]), "the 'loses row-id' row removed: %s" % (res["findings"][:1],)))
    rec = scratch_record()
    try:
        tree_parents(rec, ["B1", "B5"], COLUMNS)
        out.append(("PLANT 3", False, "overlap accepted"))
    except ViewRefused as e:
        out.append(("PLANT 3", e.name == OVERLAPPING, "two overlapping regions given to the tree: %s" % e.name))
    short = Declaration("K-COMPOSITE-SHORT", dict(rec.raw["K-COMPOSITE"], unions=rec.raw["K-COMPOSITE"]["unions"][:1]), rec)
    ok, got, want = composite_check(rec, decl=short)
    out.append(("PLANT 4", not ok, "a composite that unions only one of its two views holds %d rows, the union of both holds %d" % (len(got), len(want))))
    return out


def main(argv):
    if argv and argv[0] == "--candidate":
        text = scope_class_report(argv[1])
        if len(argv) > 3 and argv[2] == "--write":
            with open(os.path.join(argv[3], "SCOPE-CLASS-CANDIDATE.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)
        return 1 if "RED" in text.split("\n")[7] else 0
    if not argv or argv[0] not in ("--scratch", "--check", "--plants", "--keys", "--payload-kinds"):
        print(__doc__)
        return 3
    rec = scratch_record()
    if argv[0] == "--scratch":
        text = views_shown(rec)
        rows, findings = key_views(rec)
        if len(argv) > 2 and argv[1] == "--write":
            os.makedirs(argv[2], exist_ok=True)
            with open(os.path.join(argv[2], "VIEWS-SHOWN.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            with open(os.path.join(argv[2], "KEY-VIEWS.tsv"), "w", encoding="utf-8") as fh:
                fh.write(keys_tsv(rows))
        else:
            sys.stdout.write(text)
        return 1 if findings else 0
    if argv[0] == "--payload-kinds":
        text = payload_tsv(payload_census())
        if len(argv) > 2 and argv[1] == "--write":
            os.makedirs(argv[2], exist_ok=True)
            with open(os.path.join(argv[2], "PAYLOAD-KINDS.tsv"), "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)
        return 1 if payload_findings(payload_census(), rec) else 0
    if argv[0] == "--keys":
        rows, findings = key_views(rec)
        sys.stdout.write(keys_tsv(rows))
        for f in findings:
            print("RED", f)
        return 1 if findings else 0
    if argv[0] == "--check":
        res = check_all(rec)
        for i, ok, text in res:
            print("%s %s %s" % ("GREEN" if ok else "RED", i, text))
        return 0 if all(ok for _, ok, _ in res) else 1
    res = plants()
    for n, ok, text in res:
        print("%s %s %s" % ("GREEN" if ok else "RED", n, text))
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
