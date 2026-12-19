# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library module of the live reading: it asks the one decider over a reading of the record that grows at each act; it writes no row, no file and no folder,
# signs nothing and decides no act of its own).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""THE LIVE READING (AWIG-SW6E PART LR-2). The one decider (loop.py, decide) asked over a reading of the record that GROWS AT EACH ACT, from the place where an act is held at the gate's authority step. THREE functions and no second definition of anything:

  load(copy_dir)                      the chain's output for the founding (candidate-founding.lines, candidate-names.tsv), read ONCE into a Record: the reading
  ask(reading, operation, actor, obj, tgt, params)
                                      an act as the gate holds it at its authority step (operation, actor, the draft's object and target, the call's inputs) asked of the one decider over the reading at its LAST line,
                                      by the measure's own ask (sw6e_comparison.ask) with the births and kinds of the names that no row bore (sw6e_comparison.kind_links_of, PART KL-1)
  advance(reading, operation, actor, obj, tgt, params, allowed)
                                      after an ALLOWED act the reading grows by that act's own rows, by the scenario run's own advance (scenarios.Copy.lay over loop.Record.grown); a refused act advances nothing

THE ONE RULE OF THE ADVANCE (plan list ADDENDUM 10b item 3), kept in scenarios.py and never here: a thing that an allowed act brings into being is born by that act's own row, with its kind and its class from the act, never by a scaffold row.
The reading is kept in memory and is never the record: it writes no row, no file and no folder. A caller inside the kernel is PART SW-1's; this part holds the callers of the tests only.

This module imports nothing at start (the package's one-load test imports every file of the package); the modules of the measure and of the decider load on first use."""
import sys, os, importlib

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = {}          # the loaded modules: cmp (the measure), sc (the scenario run), loop (the decider)


def _load():
    if M:
        return
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    M["cmp"] = importlib.import_module("tools.constitution.sw6e_comparison")
    M["cmp"]._load()
    M["sc"] = importlib.import_module("tools.constitution.scenarios")
    M["loop"] = importlib.import_module("tools.constitution.loop")


class ReadingRefused(ValueError):
    """the reading cannot grow by an act's rows: loop.Record.grown refused it by name (the whole build would be needed); named for the caller, never repaired here"""


class Reading(object):
    """the Record of the founding as it stands after the acts advanced so far; `copy` = the scenarios.Copy it was read from (its names table, its maker). Never written to: advance returns another Reading."""
    __slots__ = ("record", "copy", "advanced")

    def __init__(self, record, copy, advanced=0):
        self.record, self.copy, self.advanced = record, copy, advanced

    def last_line(self):
        """the line at which an act is asked: the one after the last line of the Record"""
        return len(self.record.lines) + 1

    def bd(self):
        """the world as the measure's ask reads it"""
        r = self.record
        return {"record": r, "lines": r.lines, "table": r.table, "at": self.last_line()}


def load(copy_dir):
    """the founding's chain output loaded ONCE: the Record over the copy's rows, the side file's things, the definitions (sw6e_comparison.copy_state, without the booted base: nothing of the chain's translation is called)"""
    _load()
    cmp = M["cmp"]
    if cmp.S.get("copy") is not None and cmp.S["copy"].dir != copy_dir:
        cmp.S.clear()          # another copy than the one loaded: its state is read again from its own rows
        cmp._load()
    cmp.CFG["copy"] = copy_dir
    cmp.copy_state(boot=False)
    c = cmp.S["copy"]
    return Reading(c.base, c)


def ask(reading, operation, actor, obj, tgt=None, params=None, word=None, as_draft=False):
    """-> the verdict (sw6e_comparison.ask's own dict: verdict, cite, axes, read) of the act asked over the reading at its last line. `operation` = the operation executed; `word` = the action word of the draft (the operation's own where none is given); `tgt` = the object where the act names no other (R14).
    The names of the act that no row of the reading bore are born with the act's own rows, each with its kind; `as_draft` asks the act as the measure asks a REFUSED act's draft (no birth, no kind link, no place): for the caller that already holds the old answer."""
    _load()
    cmp = M["cmp"]
    bd = reading.bd()
    tgt = tgt if tgt else obj
    opx, _basis = cmp.asked_operation(bd, word or operation, operation)
    births, links, place = [], [], None
    if not as_draft:
        births = cmp.new_names(bd["table"], [{"actor": actor, "action": word or operation, "object": obj, "target": tgt}])
        links = cmp.kind_links_of(operation, obj, tgt, births, bd, {}, dict(cmp.thing_kinds(operation, obj, tgt)))
        place = cmp.place_of(operation, params)[0]
    return cmp.ask(bd, {"actor": actor, "operation": opx, "object": obj, "target": tgt}, births, links, place)


def advance(reading, operation, actor, obj, tgt=None, params=None, allowed=True, word=None):
    """-> the reading after the act: the same reading where the act was refused; else the reading grown by the act's own row (scenarios.Copy.lay), and, where the act is an actor-making one that states a class, the actor's one class link. Raises ReadingRefused where the Record cannot grow by it."""
    if not allowed:
        return reading
    _load()
    cmp, sc = M["cmp"], M["sc"]
    cls = cmp.actor_class_of(reading.record, operation, params, reading.last_line()) if (word or operation) == operation else None
    t_act, tgt = tgt if tgt else None, tgt if tgt else obj
    bd = reading.bd()          # the advance lays what the ask bore: the births, the kind links by KL-1's one reading, the place, then the act's own row and a made actor's class link
    births = cmp.new_names(bd["table"], [{"actor": actor, "action": word or operation, "object": obj, "target": tgt}])
    links = cmp.kind_links_of(operation, obj, tgt, births, bd, {}, dict(cmp.thing_kinds(operation, obj, tgt)))
    place = cmp.place_of(operation, params)[0] if (word or operation) == operation else None
    g = reading.copy.lay(reading.record, [(sc.ACT_KIND, actor, word or operation, obj, t_act, cls or 0)], links, {obj: place} if place and isinstance(obj, str) else None)
    if g is None:
        raise ReadingRefused("the Record cannot grow by the rows of %s over %s: loop.Record.grown refused" % (operation, obj))
    return Reading(g, reading.copy, reading.advanced + 1)
