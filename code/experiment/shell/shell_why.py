#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word why: the rows of the rule that the last answer cited, the point of the last act sent at Enter with each dimension's value and set, and the chain from the rule up to the founding; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_why.py - THE SHELL's WORD why (design/83, P2W1; B13 and [L47] (6), P6B). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
The one reading upward: a rule is made by the actor of its first row, which cites a rule; the chain goes up by the cited rule and ends at the first row that stands before the cut (the founder asserted it in the first rows and no rule stands above it), or at a row that cites no rule.
Every line that this part shows names a row of the record by its line, or a figure that the record's own readings return. Every whole sentence is read from its text row by texts_of (uses 'why-steps' and 'why-founded'); this part holds no sentence."""
import sys

sys.dont_write_bytecode = True

import writer as wr                                  # the one writer module of the shell (its refusal of a second birth is named in why)
from tools.refound import line_form                  # run only: decode_line (a row's actor and the rule it cites)
from shell_lines import PLACES, plain

STEPS_USE, FOUNDED_USE = "why-steps", "why-founded"   # the uses of the texts that this part shows, by name only
POINT = "  point:    %s %s %s at line %d"             # the answer lines of the code: a label and the figures
RULE = "  rule:     %s"
DIMENSION = "  %s:  %s  in  %s:  %s"
MADE_BY = "  made by: %s at line %d, under %s"
FOUNDED = "  founded:  line %d"
CITES = "  cites:    %s, line %d"
AGAIN = "  again:    %s, line %d"
NOTHING = "none"
AXES = ("actor",) + tuple(PLACES)                  # the four axes of the act in the order of the record's act (loop.py ACT_AXES): the actor, then the three typed places
END_FOUNDED, END_CITES, END_AGAIN = "founded", "cites", "again"   # how a chain ends
NEAREST_LABEL = "  nearest: "                        # the label of the line that after_lines builds for the rules nearest to an act that no rule allows


class ShellWhy(object):
    def first_step(self, rule):
        """-> (the line of the first row of the rule, that row's actor, the rule that row cites or None), the row decoded by the one decoder; None for a name with no rows of its own in the record (the decider's default no, a refusal by form)."""
        rows = self.rec.rows.get(rule)
        if not rows:
            return None
        line = rows[0][0]
        row = line_form.decode_line(self.rec.lines[line - 1], self.rec.table)[0]
        return line, plain(row.get("actor")), plain(row.get("rule_cited"))

    def upward(self, rule):
        """-> the steps of the chain from the rule up, each (the rule, the line of its first row, that row's actor, the rule that row cites, how the chain ends there or None). Up by the cited rule, tests in this order for each step: the first row stands before the cut (the chain ends, founded); the row cites no rule, or a name that is no rule (the chain ends, cites); the cited rule is one that this chain holds already (the chain ends, again, never a loop); else up by the cited rule. [] for a name with no rows."""
        steps, lines = [], {}
        while True:
            got = self.first_step(rule)
            if got is None:
                return steps
            line, actor, cited = got
            lines[rule] = line
            cut = self.rec.cut
            if cut is not None and line < cut:
                return steps + [(rule, line, actor, cited, END_FOUNDED)]
            if cited is None or not self.rec.rows.get(cited):
                return steps + [(rule, line, actor, cited, END_CITES)]
            if cited in lines:
                return steps + [(rule, line, actor, cited, END_AGAIN)]
            steps.append((rule, line, actor, cited, None))
            rule = cited

    def made_by(self, cite):
        """-> ONE answer line, the first step of the chain of the cited rule: who made the rule, at which line, under which rule; [] for a cite with no rows of its own (the decider's default no, a refusal by form)."""
        steps = self.upward(cite)
        return [MADE_BY % (steps[0][2], steps[0][1], steps[0][3] or NOTHING)] if steps else []

    def dimension_lines(self, told, v):
        """-> for each of the act's four axes that the cited rule's scope names, the actor first: the act's value, the set that the rule names (the scope in force at the act's line) and the member reading's own answer, called with the act's own write rows for a write. A situation axis is held whole: no line."""
        at, rec = v["at"], self.rec
        scope = rec.scope_at(v["cite"], at) or {}
        own = rec.own_links(told["rows"], at) if told.get("rows") else ()
        out = []
        for axis in AXES:
            cls = scope.get(axis)
            if cls is not None:
                out.append(DIMENSION % (axis, told[axis], cls, "yes" if rec.member(cls, told[axis], axis, own, at) else "no"))
        return out

    def chain_lines(self, cite):
        """-> the lines of the chain upward from the cited rule: one line for each step, then the line that ends it (founded, with the text of the use 'why-founded'; cites; or again)."""
        steps = self.upward(cite)
        out = [MADE_BY % (actor, line, cited or NOTHING) for _rule, line, actor, cited, _end in steps]
        _rule, line, _actor, cited, end = steps[-1]
        if end == END_FOUNDED:
            return out + [FOUNDED % line] + self.texts_of(FOUNDED_USE)
        if end == END_CITES:
            return out + [CITES % (cited or NOTHING, line)]
        return out + [AGAIN % (cited, self.first_step(cited)[0])]

    def why_of_the_act(self):
        """-> the lines of B13 for the last act sent at Enter: its point; for an answer whose cite has rows, the rule, each dimension and the chain upward; for a refusal by the default no, the rules nearest to it; for a refusal by form, the point only."""
        told, v = self.last_ask
        out = [POINT % (told["operation"], told["object"], told["target"], v["at"])]
        if self.rec.rows.get(v["cite"]):
            return out + [RULE % v["cite"]] + self.dimension_lines(told, v) + self.texts_of(STEPS_USE) + self.chain_lines(v["cite"])
        return out + [ln for ln in self.after_lines(v) if ln.startswith(NEAREST_LABEL)]

    def why(self):
        if self.last is None:
            return ["why: no answer yet"]
        cite = self.last
        positions = self.rec.rows.get(cite)
        if not positions:
            out = ["why: the cite %s has no rows in the copy" % cite]
        else:
            out = ["why: the rows of %s (%d)" % (cite, len(positions))] + ["  %s  [%s]" % (self.row_text(pos), kind) for pos, kind in positions]
            out += ["  the write then refused it: %s" % wr.ALREADY_BORN] if self.refused_at_write else []
        return out + (self.why_of_the_act() if self.last_ask is not None else [])


PART = ShellWhy
ORDER = 50
WORDS = [{"word": "why", "count": 1, "method": "why", "usage": "why", "order": 20}]
