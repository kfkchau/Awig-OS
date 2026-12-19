#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the words of its answers, the closed maps of the kinds of no, and the methods that ask the one decider and build the lines of an answer; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_lines.py - THE SHELL's SHARED LINES (design/83, P2W1): plain, every constant and map of the lines the shell prints, and the methods propose, row_text, answer, unread and after_lines.
Each part of the shell is a file of its own that declares its words last (PART, ORDER, WORDS); experiment/shell/shell.py reads the parts from its folder and builds the class Shell from them."""
import difflib
import re
import sys

sys.dont_write_bytecode = True

from tools.constitution import write_acts as wa      # run only: the ask that builds the act's situation axes and calls the one decider
from tools.constitution import one_writer as ow      # run only: the one writer's typed words (REVOKE, GRANT), whose lines take no value
from tools.constitution import loop                  # run only: the one decider's own names of a refusal (LAW_DEFAULT, the form names) and the words of a situation axis (SITUATION)
from tools.constitution import reader as rd          # run only: the reader's names of a refusal
from tools.constitution import declared_in_record as dr   # run only: the names that the reader's record builder refuses with
from tools.refound import line_form                  # run only: decode_line

OWNER = "owner"                                      # design/83 O3: the actor is fixed
ASK = wa.ask                                         # the ask that the shell hands to the one writer for a written act (the function propose calls)
VIEW_SERVICE = "VIEW-SERVICE"                        # the owner's act of reading a view (the grant GRANT/VIEW-SERVICE/human)
VIEW_PREFIX = "view:"                                # the kind prefix of a view's name in the reader's table
PLACES = ("operation", "object", "target")           # the three axes of a typed act after the actor, in typing order (loop.py ACT_AXES)
MAX_LISTED = 40                                      # the most things one '?' line lists; the count of the rest is said
WOULD_PASS, WOULD_BE_REFUSED = "would pass", "would be refused"
WOULD_NOT_WRITE = "this cut would not write it"      # the last line of a '?' answer for an allowed act
WROTE_NO_ROW = "this cut wrote no row"               # the last line of an allowed act and of a view read for which no writer is built in this cut
WOULD_WRITE = "this cut would write it"              # the last line of a '?' answer for the written operation
NOT_AN_ASK_OPEN = "not an ask: type  OPERATION OBJECT TARGET"          # the line of a typed line that is no ask is built as: this opening, then for each declared word of the parts a joiner and its usage text, then the close
NOT_AN_ASK_JOIN = "  or  "
NOT_AN_ASK_CLOSE = "  or a line ending in ?"
VALUE_PAIR = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*)=([^=\s]+)")          # AWIG-SW6E PART 5N: the closed form of an act's value after the three words: name=value, the name of an input, the value one word with no further '='
VALUE_WHOLE = re.compile(r"0|[1-9][0-9]*")           # a value of digits alone is a whole number (the form's base-62 number); any other value is a word (a thing of the record, or a hash 'sha256:...') that the one function reads
NOT_AN_ASK_VALUE = "not an ask: a value of the line is refused before the ask is made"          # the first line of a line whose values the one function (Writer.input_details) refuses
VALUE_REFUSED = "  value:   %s: %s"                  # its second line: the writer's check and its words
MAX_NEAREST = 5                                      # the most rules a 'no rule allows' names, fewest failed places first
NEAR_LABEL = "  near:    "                           # the answer line of a name that is no thing in its place: this label, then the nearest real names of that place, or a count
MAX_NEAR = 5                                         # the most real names that the near line shows
NEAR_CUTOFF = 0.6                                    # the likeness (difflib) below which a name is not near; it only orders and cuts the record's own things, it decides nothing
TOLD = "this answer rests on a check that a reading computed"
UNREAD = "no reading values this situation: the question is not answered on it"          # AWIG-SW6E PART EN-1: the line of an answer whose act leaves a situation unread
NOT_NAMED = "this kind of no is not named in this cut"
CANNOT_BE_READ = "cannot be read"
CANNOT_SHOW = "this view cannot be shown"

# THE CLOSED MAP of the kinds of no: every refusal name of the one decider and of the one reader, each with its words. A name outside it shows NOT_NAMED and the name, never a guess.
# an act refused by the decider: its cite (a rule's id for membership, 'form:' and the name for the form); 'not-open' is 'ended', lane 2's, and stands outside the map
ACT_NO = {loop.LAW_DEFAULT: "no rule allows",
          "form:" + loop.NOT_A_THING: "no such thing in that place of the act",
          "form:" + loop.MISSING: "the form of the act is refused", "form:" + loop.UNATTACHED: "the form of the act is refused", "form:" + loop.UNKNOWN_COORDINATE: "the form of the act is refused",
          "form:" + loop.UNDECLARED_INPUT: "the act carries an input that the operation does not declare",
          "form:" + loop.WRONG_FIELD: "an input stands in a field that its declaration does not name",
          "form:" + loop.VALUE_OUTSIDE: "the value of an input is outside what its parameter allows",
          "form:" + loop.STAMPED_SUPPLIED: "the act supplies a field that the gate stamps",
          "form:" + loop.REQUIRED_MISSING: "an input that the operation requires is not given",
          "form:" + loop.NAME_STANDS: "the name stands already: a thing is born once",
          "form:" + loop.MADE_TOLD: "an input that the code makes is handed by the caller"}
# a view the gate allowed and the reader cannot show: the names of a declaration the reader refuses, and the names that the reader says in its own reason
DECLARATION_REFUSED = (rd.BAD_KIND, rd.NO_VIEWER, rd.BAD_MEASURE, rd.BAD_SHOWS, rd.EMPTY_REGION, rd.NOT_ON_AXIS, rd.OVERLAPPING, rd.TOUCHING, rd.EQUAL_REGIONS, rd.UNION_NO_OWN_ROWS,
                       rd.UNION_CYCLE, rd.UNION_NO_ROWS, rd.OS_ONLY, "probe-inconclusive")
READER_SAYS = {rd.ALIAS_TWICE: "two things have one plain name", rd.NOT_A_WORD: "a declaration row names no declaration word", rd.NO_BLOB_ROW: "the text of a plain name has no blob row",
               "blob-missing": "a blob is not in the copy", "blob-hash-mismatch": "the bytes of a blob are not the bytes of its hash", "blob-not-text": "a blob is not text",
               "blob-not-an-object": "a blob is not one object"}
DR_SAYS = {dr.NO_COPY: "the reader cannot read the copy"}


def plain(v):
    return v.value if isinstance(v, line_form.Detailed) else v


class ShellLines(object):
    asked = None                                     # the told act of the last propose, held inside one start and never written; None before the first ask and in a subclass whose propose sets none

    def told_act(self, operation, obj, target, rows=None, details=None):
        """-> the told act of the owner at the NEXT POSITION, the line where its row would stand ([L45]), and keep it as the last act asked; the rows are the act's own (the one writer's), none for an act with no writer. The ask reads 'line' and 'form' of a told act; the form matters only for a member row of a set.
        `details` (AWIG-SW6E PART 5N): the act's values as the one function (Writer.input_details) made them, [(field, detail text)]; the key stands only where values were typed, so a line with no value is asked as it ever was (the reader's rule: the key's presence is the ask)."""
        told = {"actor": OWNER, "operation": operation, "object": obj, "target": target, "rows": rows or [], "line": len(self.rec.lines) + 1, "form": None}
        if details is not None:
            told["details"] = details
        self.asked = told
        return told

    def values_of(self, words):
        """AWIG-SW6E PART 5N: THE VALUES OF A TYPED ACT, in the one closed form: the three words, then words that are each name=value (VALUE_PAIR; the name once). -> {} for exactly three words, {name: value} in typing order for three words and such pairs (a value of digits alone is a whole number, any other value is the word as typed), None for any other line (it is no ask with values). The typed words of a grant (REVOKE, GRANT) take none."""
        if len(words) == len(PLACES):
            return {}
        if len(words) < len(PLACES) or words[0] in (ow.REVOKE, ow.GRANT):
            return None
        out = {}
        for w in words[len(PLACES):]:
            m = VALUE_PAIR.fullmatch(w)
            if m is None or m.group(1) in out:
                return None
            out[m.group(1)] = int(m.group(2)) if VALUE_WHOLE.fullmatch(m.group(2)) else m.group(2)
        return out

    def handed_details(self, operation, values):
        """AWIG-SW6E PART 5N: THE ACT'S VALUES HANDED THROUGH THE ONE FUNCTION: the one writer's input_details, with the chain's fold (tools/refound/lift.py, loaded where the first value is typed) handed in as the writer takes it, at the next position, as the owner's. -> [(field, detail text)]; a value the function refuses is its WriteRefused (the caller shows it). An operation that is no thing of the record takes none: the ask is made as it was, and the decider says that no such thing stands."""
        if not self.rec.is_thing("operation", operation, len(self.rec.lines) + 1):
            return None
        from tools.refound import lift as chain          # run only: the chain's one fold of a detail's text, handed in
        return self.writer.input_details(operation, dict(values), len(self.rec.lines) + 1, chain, OWNER)

    def values_refused(self, refused):
        """-> the answer to a line whose values the one function refuses: the ask was not made, so no cite is set."""
        self.refused_at_write = False
        return [NOT_AN_ASK_VALUE, VALUE_REFUSED % (refused.check, refused.words)]

    def propose(self, operation, obj, target, rows=None, values=None):
        """-> the decider's answer for the act of the owner, asked at the NEXT POSITION; no row is written (a question, or an act with no writer). A written act at Enter is asked by the one writer, which is handed ASK and calls it once.
        `values` (AWIG-SW6E PART 5N): the act's typed values, {name: value}; they reach the decider as the act's details through handed_details, the ONE function, and through no other (the callers of Enter, '?' and may all come here)."""
        told = self.told_act(operation, obj, target, rows, self.handed_details(operation, values) if values else None)
        return wa.ask(self.rec, told, told["line"])

    def row_text(self, pos):
        row, times, _ = line_form.decode_line(self.rec.lines[pos - 1], self.rec.table)
        keys = ("actor", "action", "object", "target", "rule_cited")
        cells = " ".join("%s=%s" % (k, plain(row[k])) for k in keys if row.get(k) is not None)
        new = plain(row.get("object"))
        yet = " | %s has no plain name yet" % new if self.writer.is_new(new) else ""          # a thing of this sitting has no alias row: the record's own form, [L13]
        return "line %d: %s | times %s%s" % (pos, cells, " ".join(times), yet)

    def answer(self, v):
        out = ["%s" % ("ALLOWED" if v["verdict"] == "ALLOW" else "REFUSED"),
               "  cite:   %s" % v["cite"], "  by:     %s" % v["by"], "  at:     line %d" % v["at"], "  detail: %s" % v["detail"]]
        if v["cite"].startswith("form:not-a-thing"):
            out.append("  note:   an act on a thing not yet born reads REFUSED by form; the writer's part (the act's own birth rows) is not built")
        return out

    def unread(self):
        """-> the kind's line of a typed line that is no ask (kind (a)): the line cannot be read."""
        return ["  kind:    %s" % CANNOT_BE_READ]

    def near_line(self, v):
        """-> ONE answer line for the ONE failing place of a form refusal 'no such thing in that place' (the decider's refusal holds one axis): the nearest real names of that place, each a thing that the record holds on the axis at the next position, at most MAX_NEAR, by likeness; or the count 0.
        The typed name is read from the told act of the last propose; with no told act, or no name at the place, no line stands."""
        axis = v["axes"][0] if len(v["axes"]) == 1 else None
        typed = (self.asked or {}).get(axis) if axis else None
        if not isinstance(typed, str):
            return []
        things = sorted(self.rec.things(axis, self.rec.next_position()))          # the record's own list of the axis's things (a tuple in the record's order), sorted so that equal likeness reads in one order
        near = difflib.get_close_matches(typed, things, n=MAX_NEAR, cutoff=NEAR_CUTOFF)
        return [NEAR_LABEL + (", ".join(near) if near else "0 names")]

    def after_lines(self, v):
        """-> the lines that follow today's lines of the answer v of the decider, before the last line: first the line that says who made the cited rule (an answer whose cite has rows; the first step of the one reading upward, shell_why.py), then the told line, when the answer's OWN axes hold a situation axis (the ask is the only giver of one; a refusal by form read no rule and carries none), naming that axis; then, for a refusal, its kind of no.
        ONE function builds them for an act at '?' and at Enter and for a view read."""
        out = self.made_by(v["cite"])
        told = [a for a in v["axes"] if a.startswith(loop.SITUATION)] if v["by"] != "form" else []
        if told:
            out.append("  read:    %s: the axis %s" % (TOLD, ", ".join(told)))
        if v.get("unread"):          # EN-1: each situation that a rule in force names and no reading valued, by its axis name; an answer that names none of them stands as before
            out.append("  unread:  %s: the axis %s" % (UNREAD, ", ".join(v["unread"])))
        if v["verdict"] == "ALLOW":
            return out
        name = ACT_NO.get(v["cite"])
        if name is None:
            return out + ["  kind:    %s: %s" % (NOT_NAMED, v["cite"])]
        kind = ["  kind:    %s%s" % (name, " (axis: %s)" % ", ".join(v["axes"]) if v["cite"].startswith("form:") else "")]
        if v["cite"] == "form:" + loop.NOT_A_THING:
            return out + kind + self.near_line(v)
        if v["cite"] != loop.LAW_DEFAULT:
            return out + kind
        failed = sorted(((r, [a for a, ok in ans.items() if not ok]) for r, ans in v["read"]), key=lambda x: len(x[1]))        # sorted() is stable: the decider's own order among equals
        return out + kind + ["  nearest: %s fails at: %s" % (r, ", ".join(f)) for r, f in failed[:MAX_NEAREST] if f]


PART = ShellLines
ORDER = 10
WORDS = []
