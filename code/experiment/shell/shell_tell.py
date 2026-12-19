#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word tell: the links that the record's own readings give for one thing, and how two things stand on each axis where both are things; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_tell.py - THE SHELL's WORD tell (design/83 B14 v0.23, [L47] (7) v0.24, [L42] v0.25; P6F). The file declares its words last: PART (its class), ORDER, WORDS (each named word: the word, its count of words, the method that answers it, its usage text, an order number).
'tell NAME' shows the links that called readings give for the thing, each with the line of its row: its kind, the things it is inside or holds by a nesting word, and the sets that hold it; at most MAX_LISTED of each, with the count of the rest; then the text of the use tell-rest.
'tell NAME NAME' shows, for each of the four axes of an act in the record's order where both names are things of the axis, one line that names the axis: two sets by the word of the record's own query, a set and a dot by the member reading, two dots by the text of the use tell-two-dots;
where no axis holds both names, the text of the use tell-no-axis and nothing else. A name's kind on an axis is read by the record's own readings: rec.is_thing (a thing of the axis) and rec.term_set (it has a set there, or it is a dot), both at the next position.
The map from a word of the query to a use holds use names only; every sentence is read by texts_of. The word is asked of no gate and writes no row. It has no '?' form in this cut: a line ending in '?' meets the shell's fixed test first."""
import sys

sys.dont_write_bytecode = True

from tools.constitution import loop                  # run only: ACT_AXES, NEST_IN, NEST_OUT (the record's own names)
from tools.constitution import region_query as rq    # run only: RELATION_WORD (the words of the query on two sets)
from shell_lines import MAX_LISTED

TELL_KIND = "  kind:     %s  line %d"                  # an answer line of the code: a label, the other end of the link and the line of its row
TELL_INSIDE = "  inside:   %s  %s  line %d"           # the thing is the child: the other end, the link's own word, the line
TELL_HOLDS = "  holds:    %s  %s  line %d"            # the thing is the parent: the other end, the link's own word, the line
TELL_IN_SET = "  in set:   %s  on %s  line %d"        # a set that holds the thing: the set, the axis, the line of its holds row
TELL_MORE = "  more:     %d"                          # the count of the lines of one kind that are not shown
TELL_SETS = "  %s:  %s, %s:  %s"                      # two sets on an axis: the axis, the two names in the order that the word reads, the text
TELL_MEMBER = "  %s:  %s  member of  %s:  %s"        # a set and a dot on an axis: the axis, the dot, the set, yes or no
TELL_WORD = "  %s:  %s, %s:  the record's word %s"    # a word of the query that the map holds no use for: the word, never a guess
YES, NO = "yes", "no"
USE_REST, USE_NO_AXIS, USE_TWO_DOTS = "tell-rest", "tell-no-axis", "tell-two-dots"          # the uses whose texts stand after or beside the lines (archi's file and its addendum, by use)
UR, EMI, EM, ONE, IN, SOME = (rq.RELATION_WORD[k] for k in ("none", "contains", "inside", "equal", "many", "one"))          # the query's own words, read from its table
USE_OF = {UR: "separate", IN: "overlapping", EM: "nested in the core", EMI: "nested in the core", ONE: "venn2-same", SOME: "one-common-member"}          # a word of the query to the use of its text: use names only


def capped(lines):
    """-> the first MAX_LISTED lines, then one line that counts the rest when there is a rest."""
    out = lines[:MAX_LISTED]
    return out + ([TELL_MORE % (len(lines) - MAX_LISTED)] if len(lines) > MAX_LISTED else [])


class ShellTell(object):
    def tell_one(self, name):
        """'tell NAME': the links of the thing that the record's own lists give (rec.links, rec.link_lines, rec.kind_classes, rec.query.lines), each with its line, then the text of tell-rest."""
        rec = self.rec
        if name not in rec.table.births:
            return self.unread()
        at = rec.next_position()
        kinds = rec.kind_classes(at)
        kind, inside, holds = [], [], []
        for (a, b, word), pos in zip(rec.links, rec.link_lines):
            if a == name and b in kinds:
                kind.append(TELL_KIND % (b, pos))
            elif word in loop.NEST_IN + loop.NEST_OUT:
                if a == name and b not in kinds:
                    inside.append((pos, TELL_INSIDE % (b, word, pos)))
                elif b == name and a not in kinds:
                    holds.append((pos, TELL_HOLDS % (a, word, pos)))
        held = []
        for axis in rec.axes:
            for term, (members, member_lines) in rec.query.lines[axis].items():
                for member, pos in zip(members, member_lines):
                    if member == name:
                        held.append((pos, axis, term))
        in_set = [TELL_IN_SET % (term, axis, pos) for pos, axis, term in sorted(held)]
        return capped(kind) + capped([ln for _, ln in inside]) + capped([ln for _, ln in holds]) + capped(in_set) + self.texts_of(USE_REST)

    def tell_two(self, first, second):
        """'tell NAME NAME': one line for each axis of an act, in the record's order, where both names are things of the axis; the text of tell-no-axis where no axis holds both."""
        rec = self.rec
        at = rec.next_position()
        out = []
        for axis in loop.ACT_AXES:
            if not (rec.is_thing(axis, first, at) and rec.is_thing(axis, second, at)):
                continue
            one, two = rec.term_set(axis, first, at), rec.term_set(axis, second, at)
            if one is not None and two is not None:
                word = rec.query.word(first, second, axis)
                use = USE_OF.get(word)
                names = (second, first) if word == EMI else (first, second)          # the text of EM reads the first inside the second: for EMi the second name is first, so that one text serves both
                out += [TELL_SETS % ((axis,) + names + (text,)) for text in self.texts_of(use)] if use else [TELL_WORD % (axis, first, second, word)]
            elif one is not None or two is not None:
                the_set, the_dot = (first, second) if one is not None else (second, first)
                out.append(TELL_MEMBER % (axis, the_dot, the_set, YES if rec.member(the_set, the_dot, axis, at=at) else NO))
            else:
                out += [TELL_SETS % (axis, first, second, text) for text in self.texts_of(USE_TWO_DOTS)]
        return out or self.texts_of(USE_NO_AXIS)


PART = ShellTell
ORDER = 230
WORDS = [{"word": "tell", "count": 2, "method": "tell_one", "usage": "tell NAME", "order": 230},
         {"word": "tell", "count": 3, "method": "tell_two", "usage": "tell NAME NAME", "order": 231}]
