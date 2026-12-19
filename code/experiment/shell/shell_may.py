#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the words may and may OPERATION: the operations that a rule in force allows the asker now, each with one whole act that the gate allows, and the rules in force for the asker on one operation; they write nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_may.py - THE SHELL's WORDS may AND may OPERATION (design/83 [L47] (8), O42; P6G). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
'may' lists the operations that a rule in force allows the asker at the next position, each with one whole act (operation, object, target) that the one decider ALLOWS: the act is made from the rule's own sets and asked of the gate through propose, at most MAX_TRIES rules for one operation; only an act that reads ALLOWED is shown, and never one whose typed line is the written shape (shell_act.py is_written: the writer's act, which it can refuse at Enter).
'may OPERATION' lists that operation's rules in force whose actor class holds the asker, each by its four parts.
Every reading is the decider's, called: rec.rules, rec.in_force, rec.scope_at, rec.member, rec.things, rec.is_thing, rec.term_set, and propose (shell_lines.py) for the whole act. A rule's operation class is opened to operations by rec.member over the things of the operation axis; a set is opened to a leaf thing by rec.term_set and rec.is_thing.
'may' writes its wait line on the error stream before its first ask. The words are asked of no gate as words, and write no row. The only sentence is the text of the use may-head, read by texts_of."""
import sys

sys.dont_write_bytecode = True

from shell_lines import OWNER, MAX_LISTED, UNREAD
from shell_screens import on_error_stream            # the one writer of a wait line (the error stream, after a flush), as shell_view.py calls it

MAY_HEAD_USE = "may-head"                                    # the use whose text opens 'may' (archi's file, by its use)
MAY_ACT = "  %s  e.g.  %s %s %s"                             # an answer line of the code: an operation and one whole act of it
MAY_NONE = "  operations with a rule for you and no allowed whole act found:  %d"      # an answer line of the code: a label and a figure
MAY_UNREAD = "  operations with a rule for you and no allowed whole act found, for " + UNREAD + ":  %d"      # AWIG-SW6E PART SD-1 [A3]: the second count line: the operations whose tried answers name an unread axis; its label carries the product's own unread sentence
MAY_NONE_NAMES = "  %s"                                      # the names of the counted operations, after the figure, in the order met: '  <name>, <name>'
MAY_NONE_MORE = ", and %d more"                              # past MAX_LISTED names the rest is counted, on the same line (the form of the view's list)
MAY_RULE = "  %s:  who %s  may %s  on %s  toward %s"         # an answer line of the code: a rule and its four parts, in the order of the typed act
MAY_RULES = "  rules for you on this operation:  %d"         # an answer line of the code: a label and a figure
MAY_WAIT = "asking the gate for the operations:  %d"          # the wait line of 'may': a label and a count, written before the first ask, no time promised (the run is above 2 seconds on the host, A0 (6))
MAY_PLACES = ("actor", "operation", "object", "target")      # the four axes of an act, as the decider's scope names them
MAY_NOT_NAMED = "-"                                          # a place that the scope does not name
MAX_TRIES = 3                                                # the most rules of one operation whose sets are tried for an allowed whole act


class ShellMay(object):
    def may_rules(self, at):
        """-> [(rule, its scope)]: the rules of rec.rules in force at `at` whose actor class holds the asker, by the member reading on the actor axis as the decider reads it, in rec.rules's order."""
        out = []
        for rule in self.rec.rules:
            if not self.rec.in_force(rule, at):
                continue
            scope = self.rec.scope_at(rule, at)
            if scope.get("actor") is not None and self.rec.member(scope["actor"], OWNER, "actor", at=at):
                out.append((rule, scope))
        return out

    def may_opened(self, scope, at):
        """-> the operations of a rule: the things of the operation axis, in the record's order, that the member reading puts in the rule's operation class."""
        if scope.get("operation") is None:
            return []
        return [o for o in self.rec.things("operation", at) if self.rec.member(scope["operation"], o, "operation", at=at)]

    def may_listed(self, axis, term, at):
        """-> the members of the term's set at the line, in the order of the record's holds rows: rec.term_set gives the set at the line, the decider's own list of the region gives the order."""
        found = self.rec.term_set(axis, term, at)
        if found is None:
            return []
        rows = self.rec.query.lines.get(axis, {}).get(term)
        listed = [m for m in rows[0] if m in found] if rows is not None else sorted(found)
        whole = self.rec.kind_members(term, axis, at)          # AWIG-SW6E PART KD-1: a kind set lists no member row of a thing that carries its kind link; its members are the evaluator's (what it lists, then the things of the axis whose chain reaches a listed thing, in the record's order)
        return listed if whole is None else listed + [m for m in self.rec.things(axis, at) if m in whole and m not in found]

    def may_leaf(self, axis, term, at):
        """-> a leaf thing of the term's set, or None: the first member of the set that is not the term and is a thing of the axis; where that member's own set lists a thing other than itself, down into it the same way; stop at a thing with no set at the line or whose set lists only itself; a thing seen once is not taken twice."""
        seen, here, moved = {term}, term, False
        while True:
            step = None
            for m in self.may_listed(axis, here, at):
                if m not in seen and self.rec.is_thing(axis, m, at):
                    step = m
                    break
            if step is None:
                return here if moved else None
            seen.add(step)
            here, moved = step, True

    def may_act(self, operation, rules, at):
        """-> (object, target) of the first of the operation's first MAX_TRIES rules whose whole act the gate allows, asked at the next position; None where none is allowed."""
        self.may_saw_unread = False          # SD-1 [A3]: whether a tried answer named an unread axis, read by may() when no act is allowed
        for rule, scope in rules[:MAX_TRIES]:
            obj = self.may_leaf("object", scope.get("object"), at)
            target = self.may_leaf("target", scope.get("target"), at)
            if obj is None or target is None or self.is_written((operation, obj, target)):          # a line of the written shape goes to the one writer at Enter, which can refuse it: it is not an act that reads ALLOWED when typed
                continue
            answer = self.propose(operation, obj, target)
            if answer.get("unread"):
                self.may_saw_unread = True
            if answer["verdict"] == "ALLOW":
                return obj, target
        return None

    def may(self):
        at = self.rec.next_position()
        order, rules_of = [], {}
        for rule, scope in self.may_rules(at):
            for operation in self.may_opened(scope, at):
                if operation not in rules_of:
                    order.append(operation)
                rules_of.setdefault(operation, []).append((rule, scope))
        out, none, unread = [], [], []
        on_error_stream(MAY_WAIT % len(order))
        for operation in order:
            found = self.may_act(operation, rules_of[operation], at)
            if found is None:
                (unread if self.may_saw_unread else none).append(operation)          # SD-1 [A3]: an operation stands in exactly one of: an act line, the unread line, the 'none' line
            else:
                out.append(MAY_ACT % (operation, operation, found[0], found[1]))
        return self.texts_of(MAY_HEAD_USE) + out + [self.may_unread_line(unread), self.may_none_line(none)]

    def may_none_line(self, none):
        """-> the count line: its label, its figure (the count of the names) and the names of the counted operations in the order met, at most MAX_LISTED of them, then ', and <k> more' where more were counted."""
        return self.may_count_line(MAY_NONE, none)

    def may_unread_line(self, unread):
        """-> the second count line (SD-1 [A3]), built as the 'none' line is: its label, its figure, its names in the order met, the same cap, ', and <k> more'."""
        return self.may_count_line(MAY_UNREAD, unread)

    def may_count_line(self, label, names):
        line = label % len(names)
        if not names:
            return line
        more = len(names) - MAX_LISTED
        return line + MAY_NONE_NAMES % ", ".join(names[:MAX_LISTED]) + (MAY_NONE_MORE % more if more > 0 else "")

    def may_of(self, operation):
        at = self.rec.next_position()
        if not self.rec.is_thing("operation", operation, at):
            return [self.NOT_AN_ASK] + self.unread()
        out = []
        for rule, scope in self.may_rules(at):
            if scope.get("operation") is not None and self.rec.member(scope["operation"], operation, "operation", at=at):
                out.append(MAY_RULE % ((rule,) + tuple(scope.get(axis, MAY_NOT_NAMED) for axis in MAY_PLACES)))
        return out + [MAY_RULES % len(out)]


PART = ShellMay
ORDER = 240
WORDS = [{"word": "may", "count": 1, "method": "may", "usage": "may", "order": 240},
         {"word": "may", "count": 2, "method": "may_of", "usage": "may OPERATION", "order": 241}]
