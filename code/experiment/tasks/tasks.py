# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""tasks.py - THE TASK LIST WITH PERIODS AS ROWS (R-STORE, R-ID, R-VIEW). It holds only what is a task list; the typed-line body is experiment/kit/typed_line.py.

Every datum is a row on the one list (base/store.py). The kept view (base/view.py) is fed each row as it is written; the program reads its
state from that view only. The state of a task (ahead, open, late, done) is computed at the ask and written nowhere.
Every reading of a number, a day, an order or a count is a call of tasks/readings.py (R-ATOMS).
This file holds no comparison and no arithmetic operator (checked by experiment/kit/check_program.py).
"""
import os
import sys

sys.dont_write_bytecode = True

from base import atoms
from base import local_readings as L
from base import store as S
from base.view import View
from tasks import local_readings as LK
from tasks import readings

NAME = "tasks"
DEVICE = "keys"          # the device thing whose cell on FIELD holds each line as typed
FIELD = "line"
FORM = "tasks-form-1"
KIND_NAMES = ("days", "task", "device", "field")
FIELD_NAMES = ("line", "reason", "name", "first", "last", "done", "today")
FIRST_DAY = 1
HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = S.read_table(os.path.join(HERE, "MEANINGS.tsv"))
WORDS = TABLE["WORDS"]


class Refusal(ValueError):
    """A line that is refused: it writes its line report and one cell of the reason, and no row of the act."""


class Program:
    def __init__(self, store):
        self.store = store
        self.view = View()
        self.tick = 0
        self._genesis()

    # ---- the one way to write: a row on the list, then the kept view ----
    def _put(self, kind, a=None, b=None, c=None):
        row = self.store.append(self.tick, kind, a, b, c)
        self.view.apply(row)
        return row[0]

    def _thing(self, kind_id, holder_id, name=None):
        thing = self._put("BORN", kind_id, name)
        self._put("IN", thing, kind_id, "EM")
        self._put("IN", thing, holder_id, "EM")
        return thing

    def _cell(self, thing, field, value):
        return self._put("CELL", thing, field, str(value))

    def _genesis(self):
        """The beginning, at line 0: the kinds, the fields, the one thing of days with today at day 1, the device keys."""
        self._put("SEAL", FORM, atoms.WORDS_SHA256, NAME)
        self.root = self._put("BORN", None, "tasks")
        self.k = {}
        for kind_name in KIND_NAMES:
            kind_id = self._put("BORN", None, kind_name)
            self._put("IN", kind_id, self.root, "EM")
            self.k[kind_name] = kind_id
        self.days = self._thing(self.k["days"], self.root)
        self.f = {}
        for field_name in FIELD_NAMES:
            self.f[field_name] = self._thing(self.k["field"], self.root, field_name)
        self._cell(self.days, self.f["today"], FIRST_DAY)
        self.keys = self._thing(self.k["device"], self.days, DEVICE)

    # ---- what the view says ----
    def over(self):
        return L.is_ended(self.view.ended, self.root)

    def _all(self):
        """Every task ever born, in the order of birth."""
        return [t for t in self.view.order if readings.is_kind(self.view.kind_of(t), self.k["task"])]

    def _living(self):
        return [t for t in self.view.living() if readings.is_kind(self.view.kind_of(t), self.k["task"])]

    def _today(self):
        return readings.number(self.view.cell(self.days, self.f["today"]))

    def _first(self, task):
        return readings.number(self.view.cell(task, self.f["first"]))

    def _last(self, task):
        return readings.number(self.view.cell(task, self.f["last"]))

    def _named(self, name):
        for task in self._living():
            if readings.same(self.view.cell(task, self.f["name"]), name):
                return task
        return None

    def _span(self, task):
        v = self.view
        return f"{v.cell(task, self.f['name'])} {v.cell(task, self.f['first'])} to {v.cell(task, self.f['last'])}"

    def _done_on(self, task):
        return self.view.cell(task, self.f["done"])

    def _state(self, task):
        """The state of a living task, computed now: done on day X (late when X is after the last day), ahead, open or late."""
        done = self._done_on(task)
        last = self._last(task)
        if done is not None:
            if readings.before(last, readings.number(done)):
                return f"done on day {done}, late"
            return f"done on day {done}"
        today = self._today()
        if readings.before(today, self._first(task)):
            return "ahead"
        if readings.in_period(today, self._first(task), last):
            return "open"
        return "late"

    # ---- one typed line ----
    def line(self, text):
        """One typed line, one act. The line is written as a device report BEFORE the step uses it. Returns the answer lines."""
        typed = " ".join(text.split())
        if self.over() or not typed:
            return []
        self.tick = readings.next_number(self.tick)
        report = self._cell(self.keys, self.f["line"], typed)
        try:
            return self._act(typed)
        except ValueError as refusal:
            reason = " ".join(str(refusal).split())
            self._cell(report, self.f["reason"], reason)
            return [f"REFUSED: {reason}"]

    def _act(self, typed):
        head, *args = typed.split()
        row = readings.same_word(head, WORDS)
        if row is None:
            raise Refusal(f"no line is named {head}")
        return getattr(self, f"_do_{row[2]}")(head, row, args)

    def _days(self, tokens):
        """Each typed mark read by W07: its shape first (all marks), then its dot (all marks), then each must be a day (1 or more). Every refusal comes before any row of the act."""
        texts = []
        for token in tokens:
            text = LK.mark(token)
            if text is None:
                raise Refusal(f"{token} is not a number")
            texts.append(text)
        numbers = []
        for token, text in zip(tokens, texts):
            got = readings.number(text)
            if got is None:
                raise Refusal(f"the mark {token} names no dot at the measure 1")
            numbers.append(got)
        for number in numbers:
            if not readings.above_zero(number):
                raise Refusal("a day is 1 or more")
        return numbers

    def _nothing(self, head, args):
        try:
            () = args
        except ValueError:
            raise Refusal(f"{head} takes nothing")

    def _tasks_in_state(self, wanted):
        return [t for t in self._living() if readings.same(self._state(t), wanted)]

    # ---- the words a person types (the handler is named by the third column of the table of words) ----
    def _do_task(self, head, row, args):
        try:
            name, a, b = args
        except ValueError:
            raise Refusal("task takes a name and two days")
        first, last = self._days([a, b])
        try:
            readings.period(first, last)
        except ValueError:
            raise Refusal(f"{first} {last} does not run from its start to its stop")
        if self._named(name) is not None:
            raise Refusal(f"the name {name} is taken")
        task = self._thing(self.k["task"], self.days)
        self._cell(task, self.f["name"], name)
        self._cell(task, self.f["first"], first)
        self._cell(task, self.f["last"], last)
        return [f"task {name} = days {first} to {last}"]

    def _do_done(self, head, row, args):
        try:
            name, token = args
        except ValueError:
            raise Refusal("done takes a name and a day")
        (day,) = self._days([token])
        task = self._named(name)
        if task is None:
            raise Refusal(f"no living task is named {name}")
        before = self._done_on(task)
        if before is not None:
            raise Refusal(f"{name} is done already (day {before})")
        if readings.before(day, self._first(task)):
            raise Refusal(f"{name} starts on day {self.view.cell(task, self.f['first'])}")
        if readings.before(self._today(), day):
            raise Refusal(f"day {day} is after today (day {self._today()})")
        self._cell(task, self.f["done"], day)
        if readings.before(self._last(task), day):
            return [f"done {name} = on day {day}, late"]
        return [f"done {name} = on day {day}"]

    def _do_day(self, head, row, args):
        try:
            (token,) = args
        except ValueError:
            raise Refusal("day takes one number")
        (day,) = self._days([token])
        if readings.before(day, self._today()):
            raise Refusal(f"today is day {self._today()}; a day does not go back")
        self._cell(self.days, self.f["today"], day)
        return [f"today is day {day}"]

    def _do_open(self, head, row, args):
        self._nothing(head, args)
        return [self._span(t) for t in self._tasks_in_state("open")]

    def _do_late(self, head, row, args):
        self._nothing(head, args)
        return [self._span(t) for t in self._tasks_in_state("late")]

    def _do_ahead(self, head, row, args):
        self._nothing(head, args)
        return [self._span(t) for t in self._tasks_in_state("ahead")]

    def _do_list(self, head, row, args):
        self._nothing(head, args)
        return [f"{self._span(t)}: {self._state(t)}" for t in self._living()]

    def _do_end(self, head, row, args):
        try:
            (name,) = args
        except ValueError:
            raise Refusal("end takes a name")
        task = self._named(name)
        if task is None:
            raise Refusal(f"no living task is named {name}")
        self._put("END", task)
        return [f"ended {name}"]

    def _do_q(self, head, row, args):
        self._nothing(head, args)
        self._put("END", self.root)
        return []

    # ---- the end and the result ----
    def finish(self):
        """The end of the input: the list ends when no q ended it."""
        if not self.over():
            self._put("END", self.root)

    def result(self):
        v = self.view
        every = self._all()
        ended = [t for t in every if L.is_ended(v.ended, t)]
        refused = readings.holding(list(v.cells), self.f["reason"])
        done = readings.holding(list(v.cells), self.f["done"])
        return (f"lines {self.tick} tasks {readings.tally(every)} done {readings.tally(done)} ended {readings.tally(ended)} "
                f"refused {readings.tally(refused)} today {self._today()}")


def make(store):
    return Program(store)
