#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · 100% Master-Record-native constitutional world engine: reads programs and executes acts directly as real tools/refound/line_form.py Master Record rows nested in space:root (z.10S) using the nearest math components of tools/constitution/words.py (W01 distinction, W02 dot, W06 line, W07 unit, W08 distance/count/slots, W09 nested, W10 bounded dimensions, W11 time, W12 entity/existence, W13 world NS-edge vs EM-core, W14 situation projection, C10/tuple_slots, C11 region). Zero experiment/base/store.py, zero TSV blobs, zero per-program Python. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""mr_engine.py - NATIVE MASTER RECORD CONSTITUTIONAL WORLD ENGINE.

Every entity lives in real `tools/refound/line_form.py` Master Record rows:
  - Entity birth:    owner CREATE-INFO <entity> _ L21/CREATE-INFO <t1> <t2> <t3>
  - MR kind link:    owner CREATE-RELATIONSHIP <entity> <class:info_space | class:standing_item>:NS L21/CREATE-INFO ...
  - W13 world link:  owner CREATE-RELATIONSHIP <entity> <holder>:<EM | NS> L21/CREATE-INFO ...
                     (EM = core child, NS = edge child; transitively nested inside space:root z.10S)
  - A VALUE ROW (existence "there" | "not-there", a W10 dim setup, a W12 quality value) is the copy's own value-row form: the object carries ONE DETAIL,
    the dimension's id, the hyphen, then the value (`owner CREATE-RELATIONSHIP <entity>:<dim>-<value> _ <cite> <times>`, no tab, no payload).
    A value a detail cannot hold (it holds a separator, underscore, exclamation or semicolon, or is empty) is held by its hash: the detail is
    `<dim>-sha256:<hex>`, the text is the file blobs/<hex> beside the rows (line_form's own DETAIL, JOIN and DETAIL_FORBIDDEN, called, never a second form).

Program-blind: holds no word, kind, field, or answer of any program.

THE WRITES (AWIG-SW6E PART 5 SITTING 2b, item (6); archi's RL8): the machine has no road to the record of its own. Every row that a program's step writes is an act of the person who runs the program: the machine hands the rows of ONE act (a thing's birth with the links that it is born with, or one link, or one value) to THE ONE ENTRY that its caller gave it (tools/constitution/one_writer.py ProgramEntry); the one decider decides the act once, the one writer writes the rows at the lines it gives them (the machine keeps no counter), and the machine reads the lines that come back into its own view. A row that the decider refuses is not stored and ends the step by name. A machine given no entry writes nothing (EntryMissing).
"""
import hashlib
import inspect
import os
import random
import re
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENT = os.path.dirname(HERE)
REPO = os.path.dirname(EXPERIMENT)
for p in (REPO, EXPERIMENT):
    if p not in sys.path:
        sys.path.insert(0, p)

from base import atoms
from base import local_readings as L
from tools.constitution import words as W
from tools.refound import line_form

REF = atoms.REF
ATOMS = {wid: getattr(atoms, name, None) for wid, name in atoms.ATOM_IDS.items()}


class KeptAnswerDiffers(AssertionError):
    """NR-W1: a kept answer is not the word's own answer to the same question. A STOP: the call is in the message."""


class KeptAnswers:
    """NR-W1 (archi, board :12245): the runner keeps the answers it asked of the constitution's words. tools/constitution/words.py is
    NOT changed: the words stay the reference and the meaning. A kept answer is a VIEW: made from the word's own answer, equal to the
    plain reading, droppable, and held in THIS object's memory only, never in a row, in the sitting or in the record; it is dropped when a
    run begins (MRMachine) and with the process. A question is the word's name and a KEY that holds everything the answer depends on
    (the reference, the figure and measure, the line and set it reads, and where the arguments are read from the sitting, the sitting's
    line, view.rows: an answer is never served at another line). `check` is the check mode: for every question the word itself is asked
    too, and an answer that is not EQUAL to the kept one is a STOP (KeptAnswerDiffers). `enabled` False asks the word every time."""

    def __init__(self):
        self.enabled = True
        self.check = False
        self.store = {}
        self.stats = {}

    def drop(self):
        self.store = {}
        self.stats = {}

    def recall(self, word, key, ask_word):
        full = (word, key)
        s = self.stats.get(word)
        if s is None:
            s = self.stats[word] = [0, 0]                    # questions, answers served from memory
        s[0] += 1
        if not self.enabled:
            return ask_word()
        if full in self.store:
            kept = self.store[full]
            if self.check:
                fresh = ask_word()                           # check mode: the word itself, asked too; the answers must be EQUAL
                if type(fresh) is not type(kept) or fresh != kept:
                    raise KeptAnswerDiffers("%s: kept %r, the word says %r, key %r" % (word, kept, fresh, key))
                s[1] += 1
                return fresh
            s[1] += 1
            return kept
        got = ask_word()
        self.store[full] = got
        return got


KEPT = KeptAnswers()
_REFKEY = repr(REF)


def _key_unit(figure, measure):
    """W07 unit(REF, figure, measure)['dot'] reads the text of the figure and the text of the measure (Fraction of each) and the reference: nothing of the sitting."""
    return (_REFKEY, str(figure), str(measure))


def kept_unit_dot(figure, measure):
    return KEPT.recall("W07 unit", _key_unit(figure, measure), lambda: W.unit(REF, figure=figure, measure=measure)["dot"])


def _key_distance(a, b, op):
    """W08 distance(REF, a, b, op) reads NOTHING BUT ITS ARGUMENTS (read in words.py: distance, unit, line, direction, tag, dot, distinction touch no row and no module state but constants): the reference, the op and a and b BY VALUE (repr). No line in the key (the same ruling as W14 situation; check mode proves it)."""
    return (_REFKEY, op, repr(a), repr(b))


def kept_distance(a, b=None, op="distance"):
    return KEPT.recall("W08 distance", _key_distance(a, b, op), lambda: atoms.distance(REF, a, b, op=op))


def _key_region(scope, point):
    """C11 region(REF, scope, point)['holds'] reads NOTHING BUT ITS ARGUMENTS (read in words.py: region, dimension, distance touch no row, no set by reference, no module state but constants): the reference, every class of the scope (segment ends or the sequence of dots) and every value of the point, BY VALUE (repr). No line in the key (mtr's three conditions of 30 Nov; check mode proves it)."""
    return (_REFKEY, repr(tuple(scope.items())), repr(tuple(point.items())))


def kept_region_holds(scope, point):
    return KEPT.recall("C11 region", _key_region(scope, point), lambda: W.region(REF, scope, point=point)["holds"])


def _key_dot(target, pts):
    """W02 dot(x, X) reads NOTHING BUT ITS TWO ARGUMENTS (read in words.py: dot and distinction): the thing and the set, the set handed here as a list built BY VALUE from the sitting's rows (a new list each call, never the sitting's own set), held in the key by value (repr). No line in the key (mtr's three conditions; check mode proves it)."""
    return (repr(target), repr(pts))


def kept_dot(target, pts):
    return KEPT.recall("W02 dot", _key_dot(target, pts), lambda: W.dot(target, pts))


def _key_situation(sit_ref, xs, ys, ents):
    """W14 situation(sit_ref, entities, ('existence','x','y'), 0) reads NOTHING BUT ITS ARGUMENTS (read in tools/constitution/words.py: situation, time, entity, dimension, _read touch no row, no set by reference, no module state but constants):
    the reference of the set (its universe and ticks), the two axes (their sequences), and each entity's id, dimensions and every value it reads, all held here BY VALUE (repr). So no line is in the key (mtr's ruling of 30 Nov, guarantee (4)); check mode proves it."""
    return (repr(sit_ref), repr(xs), repr(ys), repr(ents))


def kept_situation(sit_ref, xs, ys, ents, ask_word):
    return KEPT.recall("W14 situation", _key_situation(sit_ref, xs, ys, ents), ask_word)

AMBIENT = ("typed", "tick", "report", "reason")             # the line's own context: the engine gives it to every run (the typed line, the tick, the report row and the reason of a refusal); a program's names are none of these


class Frames:
    """NR-R0A (the independent review, item 15 (a)): the CHECK MODE of the names a run of a MODULE holds. With `census` True (the check mode: the census of crossings) each run of a
    module has its OWN NAMES: what the caller hands by 'with' is all the module reads of the caller; what the module hands back by 'gets' is all the caller reads of it. The
    check mode is lenient: a name the module was not handed is read from the caller, a name the module wrote and gave no 'gets' is left in the caller, and every such crossing
    is RECORDED in `found` (kind in: a module read a name it was not handed; out: a caller read a name no 'gets' handed back; over: a module's name replaced a name of the
    caller's own). With `census` False (every normal run) the names are SHARED as they stood, so no output moves. Rulings of mtr (30 Nov, board :12288): (a) a procedure
    handed in by a NAME runs in the names of the frame that handed it; (b) the check 'the module never reads X' is never skipped: it runs at the run, against the module the
    step names then (k_run); (c) the frame adds no Python recursion depth that makes a kept script fail (measured, NR-R0A evidence).
    NR-R0B: THE FRAME IS ON IN EVERY RUN (`on` True, the default): a run of a module holds only what its step hands by 'with' and the line's own names (AMBIENT); the caller reads of it
    only what 'gets' takes; a name outside them is a KeyError at the step that reads it (a module that reads a name it was not handed, a caller that reads a name it was not handed back).
    `on` False is the shared names of NR-R0A's base (kept for the suite's comparison of the two runs, never used by a program). The check mode (`census` True) is the lenient run that records."""

    def __init__(self):
        self.census = False
        self.on = True
        self.found = {}

    def note(self, kind, module, name, prog, site, call=None):
        key = (kind, module, name, prog, site, call)
        self.found[key] = self.found.get(key, 0) + 1

    def drop(self):
        self.found = {}


FRAMES = Frames()


class Env(dict):
    """The names of one run. A program's line is run in one Env (kind program: `home` is itself); each run of a module is a new Env that holds only what the
    run steps handed in ('with') and the line's own names (AMBIENT). A procedure of the program that a module runs by a name it was given (a handler, a try
    step) runs in the program's Env (`home`)."""
    __slots__ = ("m", "label", "up", "home", "taint", "via", "via_step", "call", "giver")

    def __init__(self, machine, label=None, up=None):
        dict.__init__(self)
        self.m = machine
        self.label = label                      # the module's name; None for the program's own names
        self.up = up
        self.home = self if up is None else up.home
        self.giver = self                       # whose names a procedure handed in by a NAME runs in: the frame that handed it (set by the run step)
        self.taint = {}                         # census only: a name that a module left here by no 'gets' -> that module
        self.call = None                        # the step that ran this module (the program's step that hands 'with' and takes 'gets')
        self.via_step = None                    # census only: the step of that module that runs the procedure
        self.via = None                         # census only: the module that is running a procedure of the program now (the names that module holds are seen, and recorded)

    def _seen(self, name):
        """census: the names of the caller a module was not handed (or of the module that runs a procedure of the program): (holder, label) or None."""
        up = self.up
        while up is not None:
            if dict.__contains__(up, name):
                return up, self.label, self.call
            up = up.up
        via = self.via
        while via is not None:
            if dict.__contains__(via, name):
                return via, "callback of " + str(via.label), self.via_step
            via = via.up
        return None

    def __getitem__(self, name):
        if dict.__contains__(self, name):
            if self.taint and name in self.taint:
                FRAMES.note("out", self.taint[name][0], name, self.m.prog_name, self.m.site_name(), self.taint[name][1])
            return dict.__getitem__(self, name)
        if FRAMES.census and (self.up is not None or self.via is not None):
            got = self._seen(name)
            if got is not None:
                FRAMES.note("in", got[1], name, self.m.prog_name, self.m.site_name(), got[2])
                return dict.__getitem__(got[0], name)
        raise KeyError(name)

    def __contains__(self, name):
        if dict.__contains__(self, name):
            if self.taint and name in self.taint:
                FRAMES.note("out", self.taint[name][0], name, self.m.prog_name, self.m.site_name(), self.taint[name][1])
            return True
        if FRAMES.census and (self.up is not None or self.via is not None):
            got = self._seen(name)
            if got is not None:
                FRAMES.note("in", got[1], name, self.m.prog_name, self.m.site_name(), got[2])
                return True
        return False

    def __setitem__(self, name, value):
        if self.taint:
            self.taint.pop(name, None)
        dict.__setitem__(self, name, value)

    def get(self, name, default=None):
        return self[name] if name in self else default


OWNER = "owner"
ACT_BIRTH = "CREATE-INFO"
ACT_REL = "CREATE-RELATIONSHIP"
CITE_INFO = "L21/CREATE-INFO"
KIND_SPACE = "class:info_space"
KIND_ITEM = "class:standing_item"
SPACE_ROOT = "space:root"
SPACE_COMPONENTS = "space:components"
SPACE_PROGRAMS = "space:programs"
DIM_EXISTENCE = "existence"
VAL_THERE = "there"
VAL_NOT_THERE = "not-there"
DIM_LOCAL_NAME = "mrprog:dim:local-name"
DIM_WHAT = "mrprog:dim:what"
DIM_EXAMPLE = "mrprog:dim:example"
PART_PREFIX = "mrprog:dim:part:"
OWN_KINDS = {
    ":word": "mrprog:kind:word",
    ":proc": "mrprog:kind:proc",
    ":step": "mrprog:kind:step",
    ":part": "mrprog:kind:part",
    ":record": "mrprog:kind:record",
}
KIND_OF_KINDS = "mrprog:kind:kind"


class Halt(Exception):
    """A refused line: stops remaining steps of the current line."""


class EntryMissing(Exception):
    """AWIG-SW6E PART 5 SITTING 2b: a machine that holds no entry writes no row. Every row of a program's step is an act of the person who runs the program, decided by the one decider and written by the one writer; the machine is handed the entry that does both (its caller's), and has no road of its own to the record."""


def flat(value, sep=" "):
    if isinstance(value, (list, tuple)):
        return sep.join(flat(x, sep) for x in value)
    return str(value)


class Shown:
    def __init__(self, env, sep=" "):
        self.env = env
        self.sep = sep

    def __getitem__(self, key):
        return flat(self.env[key], self.sep)


def wants_ref(fn):
    first = next(iter(inspect.signature(fn).parameters), None)
    return not atoms.distinction(first, "ref")


HASH_REF = "sha256:"                  # a held text: the hash as the value's text, the text is the file blobs/<hex> (the copy's own hold; lift.py: "a hash as its text")
BLOBS = os.path.join(HERE, "programs", "blobs")
_TEXTS = {}                            # content-addressed, process-wide: hex -> text (a text the machine or the compiler has held, or read from BLOBS)


def value_detail(text):
    """-> the value as the one detail of a value row: the text itself where line_form's detail can hold it, else its hash (sha256:<hex>, the text kept in _TEXTS)."""
    if text and not text.startswith(HASH_REF) and not any(c in line_form.DETAIL_FORBIDDEN for c in text):
        return text
    h = hashlib.sha256(text.encode("utf-8")).hexdigest()
    _TEXTS[h] = text
    return HASH_REF + h


def value_row(owner_z, rel_z, ent_z, dim_z, cite_z, times, text):
    """-> one value row in the copy's own form: the object detailed with the dimension's id, the hyphen and the value; no target, no tab, no payload."""
    return "%s %s %s%s%s%s%s _ %s %s\n" % (owner_z, rel_z, ent_z, line_form.DETAIL, dim_z, line_form.JOIN, value_detail(text), cite_z, times)


def held_text(h):
    """-> the text held by the hash h: _TEXTS, else the file BLOBS/h, its bytes checked against the hash."""
    if h not in _TEXTS:
        path = os.path.join(BLOBS, h)
        if not os.path.isfile(path):
            raise ValueError("held text missing: sha256:%s (no entry and no file %s)" % (h, path))
        with open(path, "rb") as fh:
            raw = fh.read()
        if hashlib.sha256(raw).hexdigest() != h:
            raise ValueError("held text does not match its hash: sha256:%s" % h)
        _TEXTS[h] = raw.decode("utf-8")
    return _TEXTS[h]


def read_value(detail):
    """-> (the dimension's id, the value text) of the detail of a value row."""
    dim_tok, _, val = detail.partition(line_form.JOIN)
    if val.startswith(HASH_REF):
        val = held_text(val[len(HASH_REF):])
    return line_form.parse_id(dim_tok), val


def parse_mr_line_fast(raw_line):
    """Parse one `line_form.py` line into (actor_id, action_id, obj_id, tgt_base_id, tgt_extra, obj_detail): the detail of the object, None where it has none (a value row's is `<dim id>-<value>`)."""
    line = raw_line.rstrip("\r\n")
    head = line.partition("\t")[0]
    parts = head.split(" ")
    actor_tok, act_tok, obj_tok, tgt_tok = parts[0], parts[1], parts[2], parts[3]

    def base_id(tok):
        if tok == "_":
            return None
        b = tok.split(":", 1)[0]
        return line_form.parse_id(b) if b.startswith(("z.", "t.")) else None

    tgt_base, _, tgt_extra = tgt_tok.partition(":")
    tgt_id = None if tgt_tok == "_" else (line_form.parse_id(tgt_base) if tgt_base.startswith(("z.", "t.")) else None)
    obj_detail = obj_tok.partition(line_form.DETAIL)[2] or None
    return base_id(actor_tok), base_id(act_tok), base_id(obj_tok), tgt_id, (tgt_extra or None), obj_detail


def _parse_num(val):
    """Read an integer dot via W07 unit (measure 1), returning int or original value if not numeric."""
    if isinstance(val, int) and not isinstance(val, bool):
        return val
    if isinstance(val, str) and val.lstrip("-").isdigit():
        return kept_unit_dot(val, 1)
    return val


class MRView:
    """Derived constitutional view built purely from real `line_form.py` Master Record rows.
    Tracks W12 existence (there/not-there), W13 world nesting with latest venn2 geometry (EM core vs NS edge),
    W10 dimension ranges (field-range), and W12 quality values."""

    def __init__(self, table, base_len=0):
        self.table = table
        self.rows = base_len
        self.act_birth_id = table.births[ACT_BIRTH]
        self.act_rel_id = table.births[ACT_REL]
        self.dim_existence_id = table.births[DIM_EXISTENCE]
        self.dim_kind_id = table.births["field-kind"]
        self.dim_range_id = table.births["field-range"]
        self.kind_space_id = table.births[KIND_SPACE]
        self.kind_item_id = table.births[KIND_ITEM]
        self.meta_kinds = {self.kind_space_id, self.kind_item_id}
        self.em_id = table.births.get("EM")
        self.ns_id = table.births.get("NS")
        self.dim_local_name_id = table.births.get(DIM_LOCAL_NAME)
        self.dim_what_id = table.births.get(DIM_WHAT)
        self.dim_example_id = table.births.get(DIM_EXAMPLE)
        self.space_programs_id = table.births.get(SPACE_PROGRAMS)
        self.space_components_id = table.births.get(SPACE_COMPONENTS)
        self.space_root_id = table.births.get(SPACE_ROOT)
        self.own_kind_ids = {k: table.births[v] for k, v in OWN_KINDS.items() if v in table.births}
        self.part_dim_ids = {
            name[len(PART_PREFIX):]: pos
            for name, pos in table.births.items()
            if name.startswith(PART_PREFIX)
        }

        self.order = []          # entity birth positions in MR order
        self.living = {}         # pos -> True (there) / False (not-there)
        self.in_em = {}          # member -> [holder, ...] for all W13 nesting links (EM or NS, excluding MR meta-kind links)
        self.children_em = {}    # holder -> [member, ...] in birth/link order
        self.rel_geom = {}       # (member, holder) -> latest venn2 geometry ("EM" or "NS")
        self.vals = {}           # (entity, dim) -> latest value
        self.having_dim = {}     # dim -> [entity, ...] unique in first-write order
        self._having_seen = {}   # dim -> set(entity)
        self.local_name = {}     # entity -> local name string

    def _geom_word(self, extra):
        if extra == "EM" or (self.em_id is not None and extra == line_form.id_text(self.em_id)):
            return "EM"
        if extra == "NS" or (self.ns_id is not None and extra == line_form.id_text(self.ns_id)):
            return "NS"
        return None

    def apply_raw(self, pos, raw_line):
        self.rows = pos
        _actor, act_id, obj_id, tgt_id, tgt_extra, detail = parse_mr_line_fast(raw_line)
        if act_id == self.act_birth_id and obj_id is not None:
            if obj_id not in self.living:
                self.order.append(obj_id)
                self.living[obj_id] = True
        elif act_id == self.act_rel_id and obj_id is not None:
            if tgt_id is not None and tgt_extra is not None:
                geom = self._geom_word(tgt_extra)
                if geom is not None and tgt_id not in self.meta_kinds:
                    self.rel_geom[(obj_id, tgt_id)] = geom
                    holders = self.in_em.setdefault(obj_id, [])
                    if tgt_id not in holders:
                        holders.append(tgt_id)
                        self.children_em.setdefault(tgt_id, []).append(obj_id)
            elif detail is not None:
                dim_id, val = read_value(detail)
                if dim_id == self.dim_existence_id:
                    self.living[obj_id] = (val != VAL_NOT_THERE)
                else:
                    self.vals[(obj_id, dim_id)] = val
                    seen = self._having_seen.setdefault(dim_id, set())
                    if obj_id not in seen:
                        seen.add(obj_id)
                        self.having_dim.setdefault(dim_id, []).append(obj_id)
                    if dim_id == self.dim_local_name_id:
                        self.local_name[obj_id] = val
        return self

    def clone(self):
        c = MRView.__new__(MRView)
        c.table = self.table
        c.rows = self.rows
        c.act_birth_id = self.act_birth_id
        c.act_rel_id = self.act_rel_id
        c.dim_existence_id = self.dim_existence_id
        c.dim_kind_id = self.dim_kind_id
        c.dim_range_id = self.dim_range_id
        c.kind_space_id = self.kind_space_id
        c.kind_item_id = self.kind_item_id
        c.meta_kinds = self.meta_kinds
        c.em_id = self.em_id
        c.ns_id = self.ns_id
        c.dim_local_name_id = self.dim_local_name_id
        c.dim_what_id = self.dim_what_id
        c.dim_example_id = self.dim_example_id
        c.space_programs_id = self.space_programs_id
        c.space_components_id = self.space_components_id
        c.space_root_id = self.space_root_id
        c.own_kind_ids = self.own_kind_ids
        c.part_dim_ids = self.part_dim_ids
        c.order = list(self.order)
        c.living = dict(self.living)
        c.in_em = {k: list(v) for k, v in self.in_em.items()}
        c.children_em = {k: list(v) for k, v in self.children_em.items()}
        c.rel_geom = dict(self.rel_geom)
        c.vals = dict(self.vals)
        c.having_dim = {k: list(v) for k, v in self.having_dim.items()}
        c._having_seen = {k: set(v) for k, v in self._having_seen.items()}
        c.local_name = dict(self.local_name)
        return c

    def snapshot(self):
        return {
            "rows": self.rows,
            "order": tuple(self.order),
            "living": tuple(sorted(self.living.items())),
            "in_em": tuple(sorted((k, tuple(v)) for k, v in self.in_em.items())),
            "rel_geom": tuple(sorted(self.rel_geom.items())),
            "vals": tuple(sorted(self.vals.items())),
        }

    def val(self, entity, dim):
        return L.lookup(self.vals, (entity, dim))

    def is_living(self, entity):
        return bool(self.living.get(entity, False))

    def part(self, entity, key):
        dim = self.part_dim_ids.get(key)
        return None if dim is None else self.val(entity, dim)

    def dim_bounds(self, dim_pos):
        """Read a W10 dimension's declared finite segment (lo, hi) from its MR `field-range` row (`'lo..hi'`)."""
        rng = self.val(dim_pos, self.dim_range_id)
        if not rng or ".." not in rng:
            return None
        lo_s, hi_s = rng.split("..", 1)
        lo = None if lo_s in ("", "-") else kept_unit_dot(lo_s, 1)
        hi = None if hi_s in ("", "-") else kept_unit_dot(hi_s, 1)
        return (lo, hi)

    def edge_children(self, holder):
        """Living children of `holder` whose latest venn2 geometry to `holder` is NS (edge child)."""
        return [
            t for t in self.children_em.get(holder, ())
            if self.is_living(t) and not atoms.distinction(self.rel_geom.get((t, holder)), "NS")
        ]

    def core_children(self, holder):
        """Living children of `holder` whose latest venn2 geometry to `holder` is EM (core child)."""
        return [
            t for t in self.children_em.get(holder, ())
            if self.is_living(t) and not atoms.distinction(self.rel_geom.get((t, holder)), "EM")
        ]

    def space_closure(self, entity):
        """Every enclosing world/space of `entity` via W13 nesting links (proves transitive inheritance of space:root)."""
        seen = []
        stack = list(self.in_em.get(entity, ()))
        while stack:
            h = stack.pop(0)
            if h not in seen:
                seen.append(h)
                stack.extend(self.in_em.get(h, ()))
        return seen

    def catalog(self):
        out = {}
        order = []
        if self.space_programs_id is None:
            return order, out
        for child in self.children_em.get(self.space_programs_id, ()):
            pname = self.part(child, "name")
            if pname is None:
                continue
            order.append(pname)
            out[pname] = {
                "space_id": child,
                "space_z": line_form.id_text(child),
                "what": self.val(child, self.dim_what_id) or "",
                "example": self.val(child, self.dim_example_id) or "",
            }
        return order, out

    @classmethod
    def from_mr_slice(cls, table, first_pos, raw_lines):
        v = cls(table, first_pos - 1)
        for offset, ln in enumerate(raw_lines):
            v.apply_raw(first_pos + offset, ln)
        return v


class MRMachine:
    """Executes one program purely over real Master Record (`line_form.py`) rows using the nearest words.py components."""

    def __init__(self, base_view, prog_name, fixed_time=None, entry=None):
        KEPT.drop()                             # NR-W1: a run begins, the kept answers (a view in this memory only) are dropped
        self.view = base_view.clone()
        self.table = base_view.table
        self.prog_name = prog_name
        self.fixed_time = fixed_time or "2026-01-01T00:00:00+00:00"
        self.entry = entry                      # AWIG-SW6E PART 5 SITTING 2b: THE ONE ENTRY (tools/constitution/one_writer.py ProgramEntry): the line of a row is the line that the one writer gives it (no counter here), and a row is stored only where the one decider allows its act
        self.sitting_lines = []
        self.sitting_names = []
        self.tick = 0
        self.out = []
        self.rngs = {}
        self._run_seq = 0

        _order, cat = self.view.catalog()
        if prog_name not in cat:
            raise ValueError("no program named %s in Master Record space:programs" % prog_name)
        self.root = cat[prog_name]["space_id"]
        self.scope = {}
        self.scope[prog_name] = self.root
        for k, pos in self.view.own_kind_ids.items():
            self.scope[k] = pos
        for k, pos in self.view.part_dim_ids.items():
            self.scope["." + k] = pos
        # Inherit Layer 1 & Layer 2 reusable constitutional components from space:components (nested in space:root)
        if self.view.space_components_id is not None:
            self._index_subtree(self.view.space_components_id)
        self._index_subtree(self.root)

        self.step_kind_id = self.view.own_kind_ids[":step"]
        self.keys = self.scope[self.rootpart("device")]
        self.line_field = self.scope[self.rootpart("field")]
        self.ender = self.scope[self.rootpart("ender")]

        self._item_kind_pos = self.table.births[KIND_ITEM]
        self._exist_pos = self.table.births[DIM_EXISTENCE]

    def _index_subtree(self, holder):
        queue = list(self.view.children_em.get(holder, ()))
        seen = set()
        while queue:
            ent = queue.pop(0)
            if ent in seen:
                continue
            seen.add(ent)
            lname = self.view.local_name.get(ent)
            if lname is not None and lname not in self.scope:
                self.scope[lname] = ent
            queue.extend(self.view.children_em.get(ent, ()))

    def rootpart(self, key):
        return self.view.part(self.root, key)

    def _entry(self):
        if self.entry is None:
            raise EntryMissing("this machine holds no entry: no row of a program is written but by the one entry")
        return self.entry

    def _append_mr(self, make):
        """THE ONE FUNNEL of the machine's writes (AWIG-SW6E PART 5 SITTING 2b, item (6)): `make()` gives the rows of ONE act, in the name form, as (rows, own, birth); they go to the one entry, which asks the one decider once and, where it allows, has the one writer write them; the lines that come back are read into the machine's own view (a derived reading of the record) at the lines that the writer gave them. `own` = the rows that the decider is asked on; `birth` = the new name when the first row births it. A row that the decider refuses is not stored and raises. The rows are made only when the funnel runs (a peek replaces the funnel and makes none). -> the line of the first row."""
        rows, own, birth = make()
        made, at = self._entry().write(rows, own, birth, self.fixed_time)
        for k, line in enumerate(made):
            self.sitting_lines.append(line)
            self.view.apply_raw(at + k, line)
        return at

    def _value_row(self, entity_name, dim_pos, text):
        """-> one value row in the name form, the copy's own value-row form: the object's one detail is the dimension's id, the hyphen and the value (value_detail: the text, or its hash where a detail cannot hold it)."""
        return {"action": ACT_REL, "object": line_form.Detailed(entity_name, line_form.id_text(dim_pos) + line_form.JOIN + value_detail(text))}

    def _mr_birth(self, prog_kind_pos, holder_pos=None, geom="EM"):
        self._run_seq += 1
        entry = self._entry()
        pos = entry.position()
        name = "run:%s:%d" % (self.prog_name, pos)
        link = lambda holder, g: {"action": ACT_REL, "object": name, "target": line_form.Detailed(entry.spell("target", holder), g)}
        rows = [{"action": ACT_BIRTH, "object": name}, link(self._item_kind_pos, "NS")]
        if prog_kind_pos is not None:
            rows.append(link(prog_kind_pos, "EM"))
        h = holder_pos if holder_pos is not None else self.root
        if h != prog_kind_pos:
            rows.append(link(h, geom))
        self._append_mr(lambda: (rows, rows, name))          # the thing's birth write: its birth row and the links that it is born with, ONE act (a thing with no place is no thing of the line)
        self.sitting_names.append((line_form.id_text(pos), name))
        self._append_mr(lambda: ([self._value_row(name, self._exist_pos, VAL_THERE)], [], None))          # its existence: a row of its own, its own act
        return pos

    def _mr_link(self, member_pos, holder_pos, geom="EM"):
        """Write a W13 nesting link (:EM core or :NS edge) on the MR, allowing an edge->core or core->edge shift."""
        g = geom if geom in ("EM", "NS") else "EM"
        if self.view.rel_geom.get((member_pos, holder_pos)) == g:
            return member_pos

        def make():
            entry = self._entry()
            row = {"action": ACT_REL, "object": entry.spell("object", member_pos), "target": line_form.Detailed(entry.spell("target", holder_pos), g)}
            return [row], [row], None
        return self._append_mr(make)

    def _mr_value(self, entity_pos, dim_pos, value):
        txt = "-" if value is None else (flat(value) if isinstance(value, (list, tuple)) else str(value))
        return self._append_mr(lambda: ([self._value_row(self._entry().spell("object", entity_pos), dim_pos, txt)], [], None))

    def _mr_end(self, entity_pos):
        """W12 de-existence: record existence = not-there (no END row kind; nothing is removed)."""
        return self._append_mr(lambda: ([self._value_row(self._entry().spell("object", entity_pos), self._exist_pos, VAL_NOT_THERE)], [], None))

    # ---- typed_line contract ----
    def over(self):
        return not self.view.is_living(self.ender)

    def line(self, text, after_end=False):
        typed = " ".join(text.split())
        if self.over() and not after_end:          # after_end: a read of the board after the program's own end (the live screen holds the last board)
            return []
        handler = self.rootpart("on-line") if typed else self.rootpart("on-blank")
        if handler is None:
            return []
        self.tick = kept_distance(self.tick, 1, op="sum")
        report = self._mr_birth(None, self.keys)
        self._mr_value(report, self.line_field, typed if typed else None)
        self.out = []
        if FRAMES.census or FRAMES.on:
            env = Env(self)
            env.update(typed=typed, tick=self.tick, report=report)
        else:
            env = {"typed": typed, "tick": self.tick, "report": report}
        try:
            self.walk(self.scope[handler], env)
        except Halt:
            pass
        return self.out

    def finish(self):
        if not self.over():
            self._mr_end(self.ender)

    def result(self):
        self.out = []
        if FRAMES.census or FRAMES.on:
            env = Env(self)
            env["tick"] = self.tick
        else:
            env = {"tick": self.tick}
        self.walk(self.scope[self.rootpart("on-result")], env)
        return self.out[0]

    # ---- walking steps read purely from MRView ----
    def children(self, holder):
        sk = self.step_kind_id
        return [t for t in self.view.children_em.get(holder, ()) if sk in self.view.in_em.get(t, ())]

    def walk(self, holder, env):
        for step in self.children(holder):
            self.step(step, env)

    def step(self, step, env):
        v = self.view
        self._site = step
        gate = v.part(step, "if")
        other = v.part(step, "unless")
        if gate is not None and self.val(gate, env) is None:
            return
        if other is not None and self.val(other, env) is not None:
            return
        KINDS[v.part(step, "kind")](self, step, env)

    def site_name(self):
        """the step now being run, by its name in the program's rows (for the census of crossings)."""
        site = getattr(self, "_site", None)
        if site is None:
            return "-"
        names = self.__dict__.get("_site_names")
        if names is None:
            names = self._site_names = {pos: nm for nm, pos in self.table.births.items()}
        return names.get(site, str(site)).replace("comp:step:comp:", "comp:").replace("prog:%s:step:" % self.prog_name, "")

    def module_positions(self):
        """the procedures of the shared modules (space:components): a run of one of them has its own names."""
        got = self.__dict__.get("_module_pos")
        if got is None:
            got = self._module_pos = {pos: name for name, pos in self.scope.items() if name.startswith("comp:")}
        return got

    def val(self, tok, env):
        if tok is None or not atoms.distinction(tok, "-"):
            return None
        lead, rest = tok[:1], tok[1:]
        if not atoms.distinction(lead, "[") and tok.endswith("]"):
            return [self.val(item, env) for item in tok[1:-1].split(",")] if len(tok) > 2 else []
        if not atoms.distinction(lead, "'"):
            return int(rest) if rest.lstrip("-").isdigit() else rest
        if not atoms.distinction(lead, "@"):
            return self.scope.get(rest)
        return env[tok]

    def opd(self, step, key, env):
        return self.val(self.view.part(step, key), env)

    def members(self, spec, env):
        """the operands of a space-separated spec, a token that holds a list (a space of segments, a position) read as its members, in order."""
        out = []
        for tok in (spec or "").split():
            got = self.val(tok, env)
            if isinstance(got, list):
                out.extend(got)
            else:
                out.append(got)
        return out

    def fmt(self, pattern, env, sep=" "):
        return pattern.format_map(Shown(env, sep))

    # ---- step kinds ----
    def k_split(self, step, env):
        v = self.view
        text = self.opd(step, "from", env).split()
        env[v.part(step, "head")] = text[0] if text else None
        env[v.part(step, "rest")] = text[1:]
        env[v.part(step, "spots")] = list(enumerate(text[1:], 1))
        env[v.part(step, "first")] = text[1] if text[1:] else None

    def k_shape(self, step, env):
        v = self.view
        got = re.fullmatch(v.part(step, "pattern"), self.opd(step, "from", env))
        env[v.part(step, "into")] = got.group(1) if got else None

    def k_digest(self, step, env):
        v = self.view
        text = flat(self.opd(step, "from", env))
        env[v.part(step, "into")] = hashlib.sha256(text.encode("utf-8")).hexdigest()

    def k_draw(self, step, env):
        """Seeded draw on either explicit [lo, hi) or directly over a W10 dimension's finite field-range [lo..hi] inclusive."""
        v = self.view
        seed = self.opd(step, "seed", env)
        dim_pos = self.opd(step, "dim", env)
        if dim_pos is not None:
            lo, hi_inc = v.dim_bounds(dim_pos)
            hi = kept_distance(hi_inc, 1, op="sum")
        else:
            lo = self.opd(step, "lo", env)
            hi = self.opd(step, "hi", env)
        rng = L.lookup(self.rngs, seed)
        if rng is None:
            rng = random.Random(seed)
            self.rngs[seed] = rng
        env[v.part(step, "into")] = rng.randrange(lo, hi)

    def k_floor_unit(self, step, env):
        """GAP-CLK3 floor-split via W07 unit only: largest whole `hours` s.t. unit(hours, measure).dot <= total; remainder via W08 difference.

        Same atoms as the old recursive do-hm-walk, but one step (no recursive k_run). measure defaults to '1/60'.
        """
        v = self.view
        total = _parse_num(self.opd(step, "total", env))
        measure = v.part(step, "measure") or "1/60"
        if measure in env:                      # the size is an input: a measure named by a bind of the caller is read from it
            measure = env[measure]
        hours = 0
        while True:
            nxt = kept_unit_dot(kept_distance(hours, 1, op="sum"), measure)
            if nxt is None:
                break
            gap = kept_distance(nxt, total, op="difference")  # total - nxt
            way = kept_distance(0, gap, op="direction")
            neg = kept_distance(0, -1, op="direction")
            if not atoms.distinction(way, neg):
                break
            hours = kept_distance(hours, 1, op="sum")
        whole = kept_unit_dot(hours, measure)
        if whole is None:
            whole = 0
        rem = kept_distance(whole, total, op="difference")
        env[v.part(step, "hours") or "c_hours"] = hours
        env[v.part(step, "rem") or "c_rem"] = rem

    def k_bind(self, step, env):
        """Bind named parameters in env (used by Layer 3 programs to wire onto Layer 1/2 MR components)."""
        for pair in (self.view.part(step, "set") or "").split():
            key, tok = pair.split("=", 1)
            if key.endswith("?"):                  # an optional input: the name a caller never set reads as none (a module's input that most callers leave out)
                env[key[:-1]] = self.val(tok, env) if (tok in env or not tok[:1].isalpha()) else None
                continue
            env[key] = self.val(tok, env)

    def k_call(self, step, env):
        v = self.view
        fn = ATOMS[self.opd(step, "atom", env)]
        args = []
        for tok in (v.part(step, "args") or "").split():
            lead = tok[:1]
            if not atoms.distinction(lead, "*"):
                args.extend(self.val(tok[1:], env))
            elif not atoms.distinction(lead, "^"):
                args.extend(reversed(self.val(tok[1:], env)))
            else:
                args.append(self.val(tok, env))
        kw = {}
        for pair in (v.part(step, "kw") or "").split():
            key, tok = pair.split("=", 1)
            kw[key] = self.val(tok, env)
        op = self.opd(step, "op", env)
        if op is not None:
            kw["op"] = op
        if wants_ref(fn):
            args.insert(0, REF)
        safe = v.part(step, "safe")
        try:
            got = kept_distance(*args[1:], **kw) if fn is atoms.distance else fn(*args, **kw)
            take = v.part(step, "take")
            if take is not None:
                got = got[take]
        except ValueError:
            if safe is None:
                raise
            got = None
        env[v.part(step, "into")] = got

    def k_region(self, step, env):
        """C11 region membership: checks if point {dim: val} lies inside declared W10 `field-range` bounds of `dims` (or explicit `bounds`)."""
        v = self.view
        dims_vals = self.members(v.part(step, "dims"), env)
        at_vals = self.members(v.part(step, "at"), env)
        bounds_spec = (v.part(step, "bounds") or "").split()
        etok = v.part(step, "ends")             # the ends a caller gives for the segments, in the order of dims; a name the caller never set means: every segment's own end
        ends = None
        if etok is not None and (etok in env or not etok[:1].isalpha()):
            ends = self.val(etok, env)
        scope, point = {}, {}
        for idx, (dpos, vval) in enumerate(zip(dims_vals, at_vals)):
            dname = v.local_name.get(dpos, str(dpos))
            if bounds_spec:
                bpair = bounds_spec[idx].split("..", 1)
                lo = self.val(bpair[0], env)
                hi = self.val(bpair[1], env)
                seg = (lo, hi)
            else:
                seg = v.dim_bounds(dpos)
                if ends and idx < len(ends) and ends[idx] is not None:
                    seg = (seg[0] if seg else None, ends[idx])
            scope[dname] = {"seg": seg}
            point[dname] = _parse_num(vval)
        holds = kept_region_holds(scope, point)
        env[v.part(step, "into")] = 1 if holds else None

    def k_dot(self, step, env):
        """W02 dot membership: returns the first entity in `over` whose tuple on `dims` equals `at` (via words.dot), or None (UR)."""
        v = self.view
        items = self.opd(step, "over", env) or []
        skip = self.opd(step, "skip", env)
        dim_ids = self.members(v.part(step, "dims"), env)
        target_pt = tuple(_parse_num(val) for val in self.members(v.part(step, "at"), env))
        cand_items = [t for t in items if skip is None or atoms.distinction(t, skip)]
        pts = [tuple(_parse_num(v.val(t, d)) for d in dim_ids) for t in cand_items]
        hit = None
        if pts and kept_dot(target_pt, pts):
            for t, pt in zip(cand_items, pts):
                if not atoms.distinction(pt, target_pt):
                    hit = t
                    break
        env[v.part(step, "into")] = hit

    def _axis_seq(self, lo, hi):
        """W06 line segment lo..hi as a cached tuple of whole dots (shared across W14 situation renders)."""
        key = (lo, hi)
        cached = getattr(self, "_axis_cache", None)
        if cached is None:
            self._axis_cache = {}
            cached = self._axis_cache
        got = cached.get(key)
        if got is not None:
            return got
        W.line(REF, lo, hi)
        xs = []
        x = lo
        while True:
            xs.append(x)
            if not atoms.distinction(x, hi):
                break
            x = kept_distance(x, 1, op="sum")
        got = tuple(xs)
        cached[key] = got
        return got

    def k_situation(self, step, env):
        """W14 situation projection of a bounded 2D C11 world (x_dim, y_dim with W10 field-range) onto rendered text rows."""
        v = self.view
        x_dim, y_dim = self.members(v.part(step, "dims"), env)
        xlo, xhi = v.dim_bounds(x_dim)
        ylo, yhi = v.dim_bounds(y_dim)
        stok = v.part(step, "starts")           # the first values a caller gives for the two segments (a window inside a bigger space); a name the caller never set means: each segment's own start
        if stok is not None and stok in env and env[stok]:
            xlo = env[stok][0] if env[stok][0] is not None else xlo
            ylo = env[stok][1] if len(env[stok]) > 1 and env[stok][1] is not None else ylo
        etok = v.part(step, "ends")             # the ends a caller gives for the two segments (a live field smaller than the range); a name the caller never set means: each segment's own end
        if etok is not None and etok in env and env[etok]:
            given = env[etok]
            xhi = given[0] if given[0] is not None else xhi
            yhi = given[1] if len(given) > 1 and given[1] is not None else yhi
        spaced_tok = v.part(step, "spaced")
        spaced_val = env[spaced_tok] if spaced_tok in env else spaced_tok
        sep = " " if not atoms.distinction(spaced_val, "yes") else (v.part(step, "sep") or "")
        empty_tok = v.part(step, "empty")
        empty = "." if empty_tok is None else (env[empty_tok] if empty_tok in env else empty_tok)
        # Real W14 via words.situation; axis sequences cached per (lo,hi) on this machine.
        xs = self._axis_seq(xlo, xhi)
        ys = self._axis_seq(ylo, yhi)

        layer_specs = []
        sit_ent_ids = [self.root]
        seen_eids = {self.root}
        ent_coords = {}
        xs_set, ys_set = set(xs), set(ys)           # the cells of the window: the universe of the draw holds only the things that lie in it (a thing outside is never drawn, and the identity line of each thing costs the length of the universe)
        layers_raw = v.part(step, "layers") or v.part(step, "layer-map") or ""
        if layers_raw and " " not in layers_raw and ":" not in layers_raw and layers_raw in env:
            layers_raw = env[layers_raw] or ""
        for spec in layers_raw.split():
            sel, ch = spec.split("=", 1)
            mode, target_tok = sel.split(":", 1)
            if not atoms.distinction(mode, "pts"):
                raw_pts = self.val(target_tok, env) or []
                pts = {(_parse_num(p[0]), _parse_num(p[1])) for p in raw_pts}
                layer_specs.append(("pts", pts, ch))
                continue
            target_id = self.val(target_tok, env)
            if not atoms.distinction(mode, "marked"):     # every living thing of the kind, each drawn by its own mark (the dimension of the part mark), kept to those whose dimension `by` holds the value `is`
                ents = [t for t in v.children_em.get(target_id, ()) if v.is_living(t) and (self.root in v.in_em.get(t, ()) or self.root in v.space_closure(t))]
                by, want = self.opd(step, "by", env), self.opd(step, "is", env)
                if by is not None:
                    ents = [t for t in ents if not atoms.distinction(_parse_num(v.val(t, by)), _parse_num(want))]
                for t in ents:
                    ent_coords[t] = (_parse_num(v.val(t, x_dim)), _parse_num(v.val(t, y_dim)))
                    if t not in seen_eids and ent_coords[t][0] in xs_set and ent_coords[t][1] in ys_set:
                        seen_eids.add(t)
                        sit_ent_ids.append(t)
                layer_specs.append(("marked", ents, ch))
                continue
            if not atoms.distinction(mode, "edge"):
                ents = v.edge_children(target_id)
            elif not atoms.distinction(mode, "core"):
                ents = v.core_children(target_id)
            else:
                ents = [t for t in v.children_em.get(target_id, ()) if v.is_living(t) and (self.root in v.in_em.get(t, ()) or self.root in v.space_closure(t))]
            for t in ents:
                ent_coords[t] = (_parse_num(v.val(t, x_dim)), _parse_num(v.val(t, y_dim)))
                if t not in seen_eids and ent_coords[t][0] in xs_set and ent_coords[t][1] in ys_set:
                    seen_eids.add(t)
                    sit_ent_ids.append(t)
            layer_specs.append(("ents", ents, ch))

        sit_ref = REF._replace(universe=tuple(sit_ent_ids), ticks=(0, 1))
        asked = [(self.root, {}, {"E": {0: 1}})]            # the entities as the word takes them: id, dims (none, or the two axes), values
        for t, (gx, gy) in ent_coords.items():
            if gx in xs_set and gy in ys_set:
                asked.append((t, ("x", "y"), {"E": {0: 1}, "x": {0: gx}, "y": {0: gy}}))
        def ask_situation():
            dx_w = W.dimension(sit_ref, "x", "order", {"sequence": xs})
            dy_w = W.dimension(sit_ref, "y", "order", {"sequence": ys})
            def given(ident, dims, values):     # an entity as W.situation takes it (its ref and its spec): W.situation makes each entity once, the word itself, and refuses a wrong one there
                return {"ref": sit_ref, "spec": {"ident": ident, "dims": {"x": dx_w, "y": dy_w} if dims else {}, "values": values, "dK": None}}
            return W.situation(sit_ref, [given(i, d, vv) for i, d, vv in asked], ("existence", "x", "y"), 0)
        sit = kept_situation(sit_ref, xs, ys, asked, ask_situation)
        sit_xy = {}
        for eid, dname, val in sit:
            if dname in ("x", "y"):
                sit_xy.setdefault(eid, {})[dname] = val

        layer_maps = []
        mark_dim = self.opd(step, "mark", env)
        first = v.part(step, "first") is not None
        for lkind, payload, ch in layer_specs:
            if lkind == "pts":
                layer_maps.append((payload, ch))
            elif lkind == "marked":
                marks = {}
                for t in payload:
                    if t in sit_xy and "x" in sit_xy[t] and "y" in sit_xy[t]:
                        at = (sit_xy[t]["x"], sit_xy[t]["y"])
                        if first and at in marks:                # a caller that names the part first: a cell shows the first thing of the layer that holds it (the cursor's way), else the last
                            continue
                        marks[at] = v.val(t, mark_dim) or "?"
                layer_maps.append((marks, None))
            else:
                pts = {(sit_xy[t]["x"], sit_xy[t]["y"]) for t in payload if t in sit_xy and "x" in sit_xy[t] and "y" in sit_xy[t]}
                layer_maps.append((pts, ch))

        wtok = v.part(step, "width")                # a width the caller gives: every cell at that width, one space each side, a layer [] in brackets (none: as before)
        width = env[wtok] if (wtok is not None and wtok in env) else None
        into_tok = v.part(step, "into")
        lines_out = self.out if into_tok is None else []
        for gy in ys:
            cells = []
            for gx in xs:
                ch = empty
                pt = (gx, gy)
                brk = False
                for pts, glyph in layer_maps:
                    if pt in pts:
                        if width is not None and glyph == "[]":
                            brk = True
                            continue
                        ch = pts[pt] if glyph is None else glyph
                        break
                if width is not None:
                    body = str(ch).rjust(int(width))
                    ch = "[" + body + "]" if brk else " " + body + " "
                cells.append(ch)
            lines_out.append(("" if width is not None else sep).join(cells))
        if into_tok is not None:
            env[into_tok] = lines_out

    def k_paint(self, step, env):
        """W18 representation, W06 line: strokes drawn onto a blank picture of w columns by h rows. A stroke is `c x1 y1 x2 y2` (the character c on every cell from the first to the second along a row, a column or a 1 to 1 slope) or `box c x1 y1 x2 y2` (every cell between the corners); strokes in one text are separated by a semicolon; a later stroke covers an earlier; a stroke that is none draws nothing. into: the rows of the picture."""
        v = self.view
        w, h = int(self.opd(step, "w", env)), int(self.opd(step, "h", env))
        grid = [[" "] * w for _ in range(h)]
        texts = [t for t in (self.opd(step, "strokes", env) or []) if t is not None]
        if not atoms.distinction(v.part(step, "reverse"), "yes"):
            texts = list(reversed(texts))
        for text in texts:
            for one in str(text).split(";"):
                tok = one.split()
                if not tok:
                    continue
                box = tok[0] == "box"
                c, x1, y1, x2, y2 = tok[1] if box else tok[0], *[int(t) for t in tok[2 if box else 1:][:4]]
                if box:
                    for y in range(min(y1, y2), max(y1, y2) + 1):
                        for x in range(min(x1, x2), max(x1, x2) + 1):
                            grid[y][x] = c
                else:
                    dx, dy = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
                    for i in range(max(abs(x2 - x1), abs(y2 - y1)) + 1):
                        grid[y1 + i * dy][x1 + i * dx] = c
        env[v.part(step, "into")] = ["".join(r) for r in grid]

    def k_beside(self, step, env):
        """two blocks of text lines side by side: each line of a, then gap spaces and the same line of b where b has one."""
        v = self.view
        a, b = self.opd(step, "a", env) or [], self.opd(step, "b", env) or []
        gap = int(v.part(step, "gap") or 1)
        width = max([len(t) for t in a] or [0])
        for i, t in enumerate(a):
            self.out.append(t.ljust(width) + (" " * gap + b[i] if i < len(b) else ""))

    def k_table(self, step, env):
        """a table of text cells (the owner's word of 29 Nov 2026, one width for every cell): rows is a list of rows, a row a list of cells (a cell that is none is no cell); every column is drawn at the width of its widest cell, each cell with one space on each side, a row as long as its own cells."""
        rows = [[flat(c) for c in row if c is not None] for row in (self.opd(step, "rows", env) or [])]
        widths = []
        for row in rows:
            for at, cell in enumerate(row):
                if at == len(widths):
                    widths.append(0)
                widths[at] = max(widths[at], len(cell))
        for row in rows:
            self.out.append("".join(" " + cell.ljust(widths[at]) + " " for at, cell in enumerate(row)))

    def k_cmp(self, step, env):
        """Order/equality comparison backed directly by W08 (difference + direction) and W01 (distinction). Sets into=1 or None."""
        v = self.view
        op = v.part(step, "op")
        a = _parse_num(self.opd(step, "a", env))
        b = _parse_num(self.opd(step, "b", env))
        if not atoms.distinction(op, "eq"):
            ok = not atoms.distinction(a, b)
        elif not atoms.distinction(op, "ne"):
            ok = bool(atoms.distinction(a, b))
        else:
            gap = kept_distance(a, b, op="difference")  # b - a
            way = kept_distance(0, gap, op="direction")
            pos = kept_distance(0, 1, op="direction")
            neg = kept_distance(0, -1, op="direction")
            if not atoms.distinction(op, "lt"):
                ok = not atoms.distinction(way, pos)
            elif not atoms.distinction(op, "le"):
                ok = bool(atoms.distinction(way, neg))
            elif not atoms.distinction(op, "gt"):
                ok = not atoms.distinction(way, neg)
            else:  # ge
                ok = bool(atoms.distinction(way, pos))
        env[v.part(step, "into")] = 1 if ok else None

    def k_read(self, step, env):
        v = self.view
        got = READS[v.part(step, "what")](self, step, env)
        env[v.part(step, "into")] = got

    def k_write(self, step, env):
        v = self.view
        rkind = v.part(step, "row")
        a = self.opd(step, "a", env)
        b = self.opd(step, "b", env)
        c = self.opd(step, "c", env)
        if not atoms.distinction(rkind, "BORN"):
            got = self._mr_birth(a, b if b is not None else self.root, c if c in ("EM", "NS") else "EM")
        elif not atoms.distinction(rkind, "IN"):
            got = self._mr_link(a, b, c if c in ("EM", "NS") else "EM")
        elif not atoms.distinction(rkind, "CELL"):
            got = self._mr_value(a, b, c)
        else:
            got = self._mr_end(a)
        into = v.part(step, "into")
        if into is not None:
            env[into] = got

    def k_say(self, step, env):
        v = self.view
        sep = v.part(step, "sep")                  # a list in the pattern is joined with this text (an underscore stands for a space); none: one space
        text = self.fmt(v.part(step, "pattern"), env, " " if sep is None else sep.replace("_", " "))
        into = v.part(step, "into")
        if into is None:
            self.out.append(text)
        else:
            env[into] = text

    def k_refuse(self, step, env):
        v = self.view
        when = v.part(step, "when")
        got = self.opd(step, "of", env)
        if not atoms.distinction(when, "none"):
            hit = got is None
        elif not atoms.distinction(when, "differs"):
            hit = atoms.distinction(got, self.opd(step, "to", env))
        else:
            hit = not atoms.distinction(got, self.opd(step, "to", env))
        if not hit:
            return
        env["reason"] = self.fmt(v.part(step, "reason"), env)
        self._mr_value(env["report"], self.scope[self.rootpart("reason-field")], env["reason"])
        self.out.append(self.fmt(self.rootpart("refusal"), env))
        raise Halt

    def k_repeat(self, step, env):
        v = self.view
        each = v.part(step, "each")
        gather = v.part(step, "gather")
        got = []
        for item in self.opd(step, "over", env):
            env[each] = item
            self.walk(step, env)
            if gather is not None:
                got.append(env[gather])
        into = v.part(step, "into")
        if into is not None:
            env[into] = got

    def run_names(self, proc, seen=None):
        """(read, written) names of a procedure and of the procedures it runs by a fixed name: every word of a step's parts, and every name a step writes."""
        memo = self.__dict__.setdefault("_run_names", {})
        if proc in memo:
            return memo[proc]
        if seen is not None and proc in seen:
            return set(), set()                  # a procedure that runs itself: its names are being gathered
        seen = (seen or frozenset()) | {proc}
        v = self.view
        read, wrote = set(), set()
        stack = list(self.children(proc))
        while stack:
            st = stack.pop()
            stack.extend(self.children(st))
            for key in v.part_dim_ids:
                val = v.part(st, key)
                if val is None:
                    continue
                read.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", val))
                if key in ("into", "head", "rest", "spots", "first", "hours", "rem", "each"):
                    wrote.add(val)
                if key in ("set", "with", "gets"):
                    wrote.update(pair.split("=", 1)[0] for pair in val.split())
            if v.part(st, "kind") == "refuse":
                wrote.add("reason")
            inner = v.part(st, "proc")
            if v.part(st, "kind") == "run" and inner is not None and inner[:1] == "@":
                r2, w2 = self.run_names(self.scope.get(inner[1:]), seen)
                read |= r2
                wrote |= w2
        if len(seen) == 1:
            memo[proc] = (read, wrote)
        return read, wrote

    def layer_names(self, proc, given, env):
        """the names a module reads by the TEXT of a layer map it was handed ('pts:NAME=o ...'): the map is read by a name of the module (the step's layer-map), its text names the program's own things; each such name is read by the module and must be handed by 'with' too."""
        memo = self.__dict__.setdefault("_layer_vars", {})
        if proc not in memo:
            vs, stack = set(), list(self.children(proc))
            while stack:
                st = stack.pop()
                stack.extend(self.children(st))
                for key in ("layer-map", "layers"):
                    tok = self.view.part(st, key)
                    if tok is not None and tok[:1].isalpha() and " " not in tok and ":" not in tok:
                        vs.add(tok)
            memo[proc] = vs
        names = set()
        for pair in given:
            key, tok = pair.split("=", 1)
            if key in memo[proc]:
                text = self.val(tok, env)
                if isinstance(text, str):
                    names.update(re.findall(r"(?:^|\s)[A-Za-z]+:([A-Za-z_][A-Za-z0-9_]*)=", text))
        return names

    def k_run(self, step, env):
        """run a procedure; 'with' binds its inputs before it (as a bind's set does), 'gets' takes its results after it (a name of this program = a name of the module)."""
        v = self.view
        proc = self.opd(step, "proc", env)
        given = (v.part(step, "with") or "").split()
        taken = (v.part(step, "gets") or "").split()
        if given or taken:
            read, wrote = self.run_names(proc)
            read = read | self.layer_names(proc, given, env)
            for pair in given:
                if pair.split("=", 1)[0] not in read:
                    raise RuntimeError("run with: the module never reads %s" % pair.split("=", 1)[0])
            for pair in taken:
                if pair.split("=", 1)[1] not in wrote:
                    raise RuntimeError("run gets: the module gives no result named %s" % pair.split("=", 1)[1])
        if not (FRAMES.census or FRAMES.on):            # the shared names of NR-R0A's base (the frame off): kept for the suite's comparison only
            for pair in given:
                key, tok = pair.split("=", 1)
                env[key] = self.val(tok, env)
            self.walk(proc, env)
            for pair in taken:
                key, tok = pair.split("=", 1)
                env[key] = env[tok]
            return
        dynamic = (v.part(step, "proc") or "@")[:1] != "@"
        if proc in self.module_positions() and not dynamic:
            # a module: its own names. Only what 'with' hands comes in (and the line's own names); only what 'gets' takes comes out.
            label = self.module_positions()[proc]
            inner = Env(self, label, env)
            inner.call = self.site_name() if FRAMES.census else None
            inner.giver = env.giver if env.label == label else env      # a module that runs itself again hands the procedures it was given on, as the first run had them
            for name in AMBIENT:
                if dict.__contains__(env, name):
                    dict.__setitem__(inner, name, dict.__getitem__(env, name))
            for pair in given:
                key, tok = pair.split("=", 1)
                inner[key] = self.val(tok, env)
            self.walk(proc, inner)
            if FRAMES.census:                           # the check mode is lenient: what the module left behind stays in the caller, marked, and a read of it by the caller is a crossing
                for key, val in dict.items(inner):
                    if key not in AMBIENT and not (dict.__contains__(env, key) and dict.__getitem__(env, key) is val):
                        if dict.__contains__(env, key):         # the module's name replaces a name of the caller's own
                            FRAMES.note("over", inner.label, key, self.prog_name, self.site_name(), inner.call)
                        dict.__setitem__(env, key, val)
                        env.taint[key] = inner.taint.get(key) or (inner.label, inner.call)
            for pair in taken:
                key, tok = pair.split("=", 1)
                env[key] = inner[tok]
        else:
            # a procedure of the program, or one that a module was given by a NAME (a handler, a step to try again): it runs in the names of the frame that gave it,
            # 'with' binds there what the module hands it, 'gets' takes from there what it hands back
            target = env.giver if dynamic else env
            for pair in given:
                key, tok = pair.split("=", 1)
                target[key] = self.val(tok, env)
            if FRAMES.census and target is not env:
                before, target.via = target.via, env
                before_step, target.via_step = target.via_step, self.site_name()
                try:
                    self.walk(proc, target)
                finally:
                    target.via, target.via_step = before, before_step
            else:
                self.walk(proc, target)
            for pair in taken:
                key, tok = pair.split("=", 1)
                env[key] = target[tok]

    # ---- view readings over MRView ----
    def r_cell(self, step, env):
        v = self.view
        dim = self.opd(step, "field", env)
        got = v.val(self.opd(step, "thing", env), dim)
        if got is None:
            got = v.part(step, "default")
        # If the W10 dimension declares kind "classes", "line of numbers", or "things" (entity ref), return its integer dot/id directly!
        if got is not None and dim is not None:
            dk = v.val(dim, v.dim_kind_id)
            if dk in ("classes", "line of numbers", "things") or not atoms.distinction(v.part(step, "as"), "num"):
                got = _parse_num(got)
        return got

    def r_living(self, step, env):
        v = self.view
        kind = self.opd(step, "of-kind", env)
        root = self.root
        return [
            t for t in v.children_em.get(kind, ())
            if v.is_living(t) and (root in v.in_em.get(t, ()) or root in v.space_closure(t))
        ]

    def r_ended(self, step, env):
        """W12 de-existed entities (existence == 'not-there') of `of-kind` inside this program space."""
        v = self.view
        kind = self.opd(step, "of-kind", env)
        root = self.root
        return [
            t for t in v.children_em.get(kind, ())
            if not v.is_living(t) and (root in v.in_em.get(t, ()) or root in v.space_closure(t))
        ]

    def r_all(self, step, env):
        """Every entity ever born of `of-kind` inside this program space (living and ended)."""
        v = self.view
        kind = self.opd(step, "of-kind", env)
        root = self.root
        return [
            t for t in v.children_em.get(kind, ())
            if root in v.in_em.get(t, ()) or root in v.space_closure(t)
        ]

    def r_bound(self, step, env):
        """the start or the end ('which') of a segment (a W10 dimension): its own declared bound, or none when it has none."""
        v = self.view
        got = v.dim_bounds(self.opd(step, "thing", env))
        if got is None:
            return None
        return got[0] if not atoms.distinction(v.part(step, "which"), "start") else got[1]

    def r_edge(self, step, env):
        """W13 NS edge child of `of` (returns the single/latest living NS edge child, or None)."""
        holder = self.opd(step, "of", env)
        edges = self.view.edge_children(holder)
        return edges[-1] if edges else None

    def r_named(self, step, env):
        v = self.view
        kind = self.opd(step, "of-kind", env)
        by = self.opd(step, "by", env)
        root = self.root
        for t in v.children_em.get(kind, ()):
            if not atoms.distinction(v.local_name.get(t), by) and v.is_living(t) and (root in v.in_em.get(t, ()) or root in v.space_closure(t)):
                return t
        return None

    def r_slot(self, step, env):
        slots = self.opd(step, "of", env)
        at = self.opd(step, "at", env)
        for slot in (slots if at is not None else reversed(slots)):
            if at is None or not atoms.distinction(slot["slot"], at):
                return slot["pair"][1][1]
        return None

    def r_having(self, step, env):
        v = self.view
        field = self.opd(step, "field", env)
        root = self.root
        return [
            t for t in v.having_dim.get(field, ())
            if root in v.in_em.get(t, ()) or root in v.space_closure(t)
        ]

    def r_tuple_at(self, step, env):
        """words.tuple_slots: pick 1-based slot `at` from a sequence `of` (preserves duplicates like 'move a a')."""
        seq = self.opd(step, "of", env)
        at = self.opd(step, "at", env)
        ts = W.tuple_slots(REF, seq)
        return ts["entry"](at)

    def r_marks(self, step, env):
        """W06 line, W10 dimension: a map text (rows separated by a slash, each row from x 1, the first row y 1) read as the list of [x, y, mark] of every cell whose mark is among the marks given."""
        text, marks = self.opd(step, "rows", env), self.opd(step, "marks", env)
        return [[x, y, ch] for y, row in enumerate(str(text).split("/"), 1) for x, ch in enumerate(row, 1) if ch in marks]

    def r_where(self, step, env):
        """W01 distinction filter over `over` entities whose `field` equals `equals` (optional `first=yes` returns first or None)."""
        v = self.view
        items = self.opd(step, "over", env) or []
        dim = self.opd(step, "field", env)
        want = self.opd(step, "equals", env)
        dk = v.val(dim, v.dim_kind_id) if dim is not None else None
        is_num = dk in ("classes", "line of numbers", "things") or isinstance(want, int)
        want_num = _parse_num(want) if is_num else want
        out = []
        for t in items:
            got = v.val(t, dim)
            if got is None:
                continue
            cmp_val = _parse_num(got) if is_num else got
            if not atoms.distinction(cmp_val, want_num):
                out.append(t)
        if not atoms.distinction(v.part(step, "first"), "yes"):
            return out[0] if out else None
        return out

    def k_pair(self, step, env):
        """W03/C10 ordered pair [a, b] (or list of operands in `items`) for W09 nested / W11 time / W14 situation points."""
        v = self.view
        items = [self.val(tok, env) for tok in (v.part(step, "items") or "").split()]
        env[v.part(step, "into")] = items

    def k_values(self, step, env):
        """NR-R4a: the whole values from `from` to `to`, `by` apart (1 where none is given), as a list; with `back` set, the same values from the last to the first.
        The interval is laid by W08 sum; whether the end is passed is asked by W08 difference and direction, the way k_cmp asks it. Rows could not make a list of n
        whole values (a walk that gathers needs a list to walk over): this one step is the segment family's (values-of, all-cells)."""
        v = self.view
        lo, hi, by = self.opd(step, "from", env), self.opd(step, "to", env), self.opd(step, "by", env)
        if by is None:
            by = 1
        if lo is None or hi is None or isinstance(by, bool) or not isinstance(by, int) or by < 1:
            raise ValueError("values: a start, an end and a whole interval of 1 or more")
        past = kept_distance(0, -1, op="direction")
        got, x = [], lo
        while True:
            way = kept_distance(0, kept_distance(x, hi, op="difference"), op="direction")      # the sign of hi - x
            if not atoms.distinction(way, past):
                break
            got.append(x)
            x = kept_distance(x, by, op="sum")
        if self.opd(step, "back", env) is not None:
            got.reverse()
        env[v.part(step, "into")] = got

    def peek(self, cmd, after_end=False):
        if not cmd:
            return []
        orig_append, orig_tick, orig_out = self._append_mr, self.tick, self.out
        orig_birth, orig_val = self._mr_birth, self._mr_value
        self._append_mr = lambda *_a, **_kw: 0
        self._mr_birth = lambda *a, **kw: 0
        self._mr_value = lambda *a, **kw: 0
        try:
            return list(self.line(cmd, after_end))
        finally:
            self._append_mr, self.tick, self.out = orig_append, orig_tick, orig_out
            self._mr_birth, self._mr_value = orig_birth, orig_val


def replay_lines_from_mr(sitting_lines, line_dim_pos):
    out = []
    for ln in sitting_lines:
        detail = parse_mr_line_fast(ln)[5]
        if detail is not None:
            dim_id, val = read_value(detail)
            if dim_id == line_dim_pos:
                out.append("" if val == "-" else val)
    return out


KINDS = {
    "split": MRMachine.k_split, "read": MRMachine.k_read, "call": MRMachine.k_call, "shape": MRMachine.k_shape,
    "digest": MRMachine.k_digest, "draw": MRMachine.k_draw, "floor-unit": MRMachine.k_floor_unit,
    "bind": MRMachine.k_bind, "region": MRMachine.k_region,
    "paint": MRMachine.k_paint, "beside": MRMachine.k_beside,
    "dot": MRMachine.k_dot, "situation": MRMachine.k_situation, "table": MRMachine.k_table, "cmp": MRMachine.k_cmp, "pair": MRMachine.k_pair,
    "values": MRMachine.k_values,
    "write": MRMachine.k_write, "say": MRMachine.k_say, "refuse": MRMachine.k_refuse, "repeat": MRMachine.k_repeat,
    "run": MRMachine.k_run,
}
READS = {
    "cell": MRMachine.r_cell, "living": MRMachine.r_living, "ended": MRMachine.r_ended, "all": MRMachine.r_all,
    "edge": MRMachine.r_edge, "named": MRMachine.r_named, "slot": MRMachine.r_slot, "having": MRMachine.r_having,
    "marks": MRMachine.r_marks, "tuple-at": MRMachine.r_tuple_at, "where": MRMachine.r_where, "bound": MRMachine.r_bound,
}
