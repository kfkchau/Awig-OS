#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (the one writer of the package of the one decider: it makes the rows of a written act of the shell in RAM, asks the one decider through the ask its caller hands it, once at the record's next line, and with a store folder keeps each allowed write as one file that it reads back; it is imported, never run).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""one_writer.py - THE ONE WRITER IN THE PACKAGE OF THE ONE DECIDER (AWIG-SW6-T1; design/83 [L43], archi board :11058 (5) and :11060 (T1)).

Every written act of the shell is decided ONCE by the one decider (loop.decide) and written by this writer; no other part of the shell makes, keeps or builds a written row.
The first operation is CREATE-OP, typed in three words:  CREATE-OP NAME NAME  (the act's target is the object itself, as the copy's own creating acts hold it).
A person's bare line bears the birth row and the kind link into class:operation, as the copy's own birth write of REGISTER-CAPABILITY does, and the rows that open the operation (AWIG-SW6E, the created operation opens; tools/constitution/grant_rows.py, the ONE function, which reads the record's own grants): the operation's own region on the operation axis and one grant for each class of the record, in the same write, none where the record holds no grant. It bears nothing else: another operation's links are statements the person never sent.
The writer takes a definition's links as its input (links=): a replay gives each write of the copy its own; a bare line gives none.
Order of one write:  the ask (once, the caller's), the form check of each new row by the one decider (loop.read_form and loop.read_value), then the name table's refusal of a second birth (line_form NameTable.supplemented), then the rows in RAM, then, with a store, the file.
The rows are lines in the stored form (line_form.encode_row), held in a list. ONE build function builds the two records (the decider's and the reader's names table and lines) over the copy's lines, the texts' rows (add_base) and that list.
THE ASK IS HANDED IN: write_create, write_end and write_put_back take the told act and the ask of their caller, call the ask ONCE at the record's next line as ask(record, told, line), and write only where the verdict allows; this file names no module of the checker's.
THE ENTRY OF A PROGRAM's ROWS (AWIG-SW6E PART 5 SITTING 2b, item (6); archi's RL8): every row that a program's step writes is an act of its own and is decided by the one decider ONCE, at the record's next line, as an act of the person who runs the program; Writer.write_program_row asks, and where the decider allows it writes the row in RAM (and, with a store, as one file) and the record grows by it, so the next row is decided over a record that holds the one before. The act of a row is the act that the decider's own tell gives it (loop.py Record.act_of_write): a thing's birth write with its own links is one act, CREATE-INFO on the thing; every row after it (a link, a value row) is its own act, told as the act of the thing's creating write. A row that the decider refuses is not stored.
THE STORE: with a Store each allowed write is ONE file in the store folder, named by its first and last line, opened to be created and never replaced, written, synced, closed and read back; a write that is not stored, or reads back other bytes, is taken back.
"""
import datetime
import errno
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.constitution import loop                  # run only: the one decider's form check (read_form, read_value), its Placed and its Record
from tools.constitution import region_query as rq    # run only: segments_in_force (the stretches in which a rule stands in force, the reading in_force is built on)
from tools.constitution import grant_rows as gr      # run only: the ONE function that gives the rows of a created operation's grants, read from the record's own grants (AWIG-SW6E, the created operation opens)
from tools.refound import line_form                  # run only: encode_row, decode_line, the name table

OWNER = "owner"
SYSTEM = "SYSTEM"                                    # the actor of the one SYSTEM entry (write_system): the start's own act, never a typed line
CREATE_OP = "CREATE-OP"
CREATE_INFO = "CREATE-INFO"                          # R22: the word of the birth row of a label (an input's word that no birth row holds)
KIND_LINK = "CREATE-RELATIONSHIP"
KIND_CLASS = "class:operation"
NS = "NS"                                            # the detail of a kind link, as the copy's own birth writes hold it
OP_PREFIX = "op:"                                    # the reader's table keeps the kind prefix of an operation's name
ALREADY_BORN = "the name is born already"
REVOKE, GRANT = "REVOKE", "GRANT"                    # the typed words of the two acts on a grant (P6E): the end of a grant, and the same line that made it typed again
GRANT_PREFIX = gr.GRANT_PREFIX                       # the record's one rule of names for a grant: GRANT/<operation without op:>/<class without CAT.> (grant_rows holds the one spelling)
NO_RULE = "the name is no rule of the record"       # the words of a one-row write's refusal: the thing that its row names is no rule that the record holds
NOT_ENDED = "the grant has no end row"              # ... and for a put back of a grant that was never in force or is in force now
DIFFERS = "the typed %s differs from the rule's own: %s against %s"          # ... and for a put back whose typed part is not the rule's own: the place, the typed name, the rule's own name
STORED_LINE = "  stored:  %s, %d rows, read back equal"      # the one writer's answer line of a stored write: a label and figures, as the shell's 'wrote:' line is
STORED_REFUSED_LINE = "  stored:  refused, %s"                  # ... and of a write that is not stored: the open's answer (an error name) or READ_BACK_OTHER
READ_BACK_OTHER = "read back other"
PLACES4 = ("actor", "operation", "object", "target")  # the four typed parts of a GRANT line, in typing order, as the decider's scope names them


class WriteRefused(Exception):
    """A refusal at the write: .check names the check, .words its words, .line the line of the thing that stands (or None)."""

    def __init__(self, check, words, line=None):
        Exception.__init__(self, "%s: %s" % (check, words))
        self.check, self.words, self.line = check, words, line


class WriterFault(Exception):
    """The writer's own fault (never shown as a refusal of the person): the table refused a call the writer made wrongly."""


class RowRefused(Exception):
    """A program's row that the entry did not store: .verdict the decider's whole answer (asked once), .refusal a WriteRefused of the checks after an allow (or None), .store the store's answer (or None). The row is not in the record."""

    def __init__(self, verdict, refusal=None, store=None):
        if refusal is not None:
            words = "%s: %s" % (refusal.check, refusal.words)
        elif store is not None:
            words = "the store did not keep the write: %s" % store
        else:
            words = "%s (%s): %s" % (verdict["cite"], verdict["by"], verdict["detail"])
        Exception.__init__(self, "a row of the program is refused and not stored, %s" % words)
        self.verdict, self.refusal, self.store = verdict, refusal, store


class StoreRefused(Exception):
    """The store did not keep a write whole: .answer is the open's answer (an error name) or READ_BACK_OTHER. The writer has taken the write's rows back when it raises this."""

    def __init__(self, answer):
        Exception.__init__(self, answer)
        self.answer = answer


class Store(object):
    """THE STORE's SIDE: a folder in which each allowed write is ONE file, named by the write's first and last line ('w<first>-<last>.rows') and holding the write's rows as their encoded lines.
    The file is opened to be created and never replaced (os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND: on the host a present name is refused by the open; the body makes an append-only file and does not read O_EXCL), written, synced, closed, then READ BACK and compared byte for byte:
    a second write of one name shows as other bytes and is refused by the read-back. The folder is made with os.makedirs (exist_ok) at the first put. A refusal raises StoreRefused with its answer."""

    def __init__(self, folder):
        self.folder = folder

    def open_flags(self):
        return os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_APPEND

    def name_of(self, first, count):
        return "w%d-%d.rows" % (first, first + count - 1)

    def put(self, first, lines):
        """-> (the file name, the count of rows) once the file reads back equal to the lines; else StoreRefused."""
        name = self.name_of(first, len(lines))
        data = "".join(lines).encode("utf-8")
        try:
            os.makedirs(self.folder, exist_ok=True)
            fd = os.open(os.path.join(self.folder, name), self.open_flags(), 0o644)
        except OSError as e:
            raise StoreRefused(errno.errorcode.get(e.errno, "errno %s" % e.errno))
        try:
            view = memoryview(data)
            while len(view):
                view = view[os.write(fd, view):]
            os.fsync(fd)
        except OSError as e:
            raise StoreRefused(errno.errorcode.get(e.errno, "errno %s" % e.errno))
        finally:
            os.close(fd)
        try:
            with open(os.path.join(self.folder, name), "rb") as fh:
                back = fh.read()
        except OSError as e:
            raise StoreRefused(errno.errorcode.get(e.errno, "errno %s" % e.errno))
        if back != data:
            raise StoreRefused(READ_BACK_OTHER)
        return name, len(lines)


class Written(object):
    """What one asked write gives back: .verdict (the decider's whole answer, asked once), .at (the line of the first row, or the record's next line when nothing was written), .made (the lines written, or None),
    .refusal (a WriteRefused of the checks after an allow, or None), .stored ((file name, rows) of the store, or None with no store), .store_refused (the store's answer when it did not keep the write, or None),
    .grants ([(rule, first line, last line)] of the grants laid in the write of a created operation's birth)."""

    def __init__(self, verdict, at):
        self.verdict, self.at = verdict, at
        self.made, self.refusal, self.stored, self.store_refused = None, None, None, None
        self.grants = []          # [(rule, first line, last line)] of the grants that the write laid with a created operation's birth (none for any other write)

    def stored_line(self):
        """-> the line of the store for the screen, or None (no store, or nothing written)."""
        if self.store_refused is not None:
            return STORED_REFUSED_LINE % self.store_refused
        if self.stored is not None:
            return STORED_LINE % self.stored
        return None


def plain(v):
    return v.value if isinstance(v, line_form.Detailed) else v


def birth_row(name):
    return {"action": CREATE_OP, "object": name}


def bare_links(name):
    """-> the links of a person's bare CREATE-OP: the kind link into class:operation (the copy's lines 3959 and 3960)."""
    return [{"action": KIND_LINK, "object": name, "target": line_form.Detailed(KIND_CLASS, NS)}]


def place_of(root, place=None, values=None):
    """AWIG-SW6E PART EN-1 (archi's [A3]): the place of a thing that a written act bears, read from the RECORD the writer holds: `root` = the record's own mother space (loop.py Record.root), `place` = (the input's word, its default) of the operation's own place row, `values` = the act's inputs.
    The input's value, else its default, else the record's root. No pack file is opened and no module of the chain's tools is imported here."""
    if place is not None and values is not None:
        word, default = place
        v = values.get(word)
        if v is None or v == "":
            v = default
        if v is not None and v != "":
            return v
    return root


def place_link(name, place):
    """-> the place link of a thing that a written act bears: one nesting link (NS) of the thing into its place, as the lift lays the place link of a founding thing (tools/refound/lift.py flush_places)."""
    return {"action": KIND_LINK, "object": name, "target": line_form.Detailed(place, NS)}


def rows_of(name, links=None, root=None):
    """-> the rows of one creating write in the name form: the birth row, then the links given. A bare line (links None) gives the kind link and the place link (EN-1: the thing lies in the place that PL-1's one reading gives, the record's own root, `root` = loop.py Record.root, where no input names one; with no root given no place link is laid); links given are the rows as they stand (a replay's own rows)."""
    if links is not None:
        return [birth_row(name)] + [dict(x) for x in links]
    out = [birth_row(name)] + [dict(x) for x in bare_links(name)]
    place = place_of(root)
    return out + ([place_link(name, place)] if place is not None and place != name else [])


def act_of_row(row, name, at, actor=OWNER):
    """-> the act of one new row: the birth row is the act CREATE-OP on the thing itself (its target the object, loop.py write_of); a link row is its own act on its object and target. `actor` = the hand of the row (the owner's, as ever, or the person who runs a program)."""
    obj = plain(row["object"])
    target = plain(row.get("target")) if row.get("target") is not None else name
    return {"actor": actor, "operation": plain(row["action"]), "object": obj, "target": target, "at": at}


def clock():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def encode_rows(rows, table, cite, times, actor=OWNER):
    """-> the lines (stored form) of the rows; cite and times are one value for every row or a list with one for each row."""
    cites = cite if isinstance(cite, (list, tuple)) else [cite] * len(rows)
    whens = times if times and isinstance(times[0], (list, tuple)) else [times] * len(rows)
    return [line_form.encode_row(dict(r, actor=actor, rule_cited=c), table, list(t)) for r, c, t in zip(rows, cites, whens)]


class Writer(object):
    """The sitting's rows (lines in the stored form, in RAM) over the lines of the copy; self.rec is the decider's record over both."""

    def __init__(self, rec, store=None):
        self.store = store                           # a Store, or None: the host shell as it was, nothing stored
        self.stored = None                           # (file name, rows) of the last write that the store kept
        self.base_lines, self.base_table = list(rec.lines), rec.table
        self.rec = rec
        self.base_raw, self.base_names = [], []      # the texts' whole lines for the reader and their [(name, position)], placed by add_base (P2s-1a); empty with no texts folder
        self.rows = []                               # the sitting's lines, in order
        self.names = []                              # [(name, position)] of the things the sitting births, in order
        self.bare = []                               # the names among them that the reader spells with no kind prefix (a grant's rule and its two regions: the copy's own spelling), in order
        self.last_grants = []                        # [(rule, first line, last line)] of the grants that the last write laid
        self.grown_count, self.whole_count, self.refusals = 0, 0, []          # SW6E PART GR-1: the records made by growth, the records made whole, and the name of each refusal of Record.grown (each followed by a whole build), kept for the close

    def add_base(self, lines, raw_lines, names):
        """EXTEND THE BASE with the texts' rows (P2s-1a), before any row of the sitting. lines = the texts' decider lines (the scenarios' read_copy of the texts folder), raw_lines = the same rows' whole lines as the reader's read_copy gives them, names = [(id, name)] of the texts folder.
        The decider's base lines take the texts' lines after the copy's, its base table is supplemented with each name at the position its id names (as build supplements the sitting's births); the reader's lines and names are kept for build(reader=...); then the decider's record is built again by build.
        Refused (WriterFault): a base already extended or a sitting under way, a folder with no rows or two readings that differ, ids that do not start at the line after the base lines or name a line of no row of the folder (a texts folder made over another copy), a name the table refuses."""
        if self.rows or self.names or self.base_names:
            raise WriterFault("the base is extended once, before any row of the sitting")
        first = len(self.base_lines) + 1
        try:
            placed = [(name, line_form.parse_id(ident)) for ident, name in names]
        except line_form.LineFormRefused as e:
            raise WriterFault("the texts' names file holds an id that is no id: %s" % e)
        if not lines or not placed or len(raw_lines) != len(lines):
            raise WriterFault("the texts' folder holds no rows, or its two readings differ in their count of rows")
        if min(p for _n, p in placed) != first or max(p for _n, p in placed) >= first + len(lines):
            raise WriterFault("the texts' ids do not name lines of the texts' own rows from line %d (a texts folder made over another copy)" % first)
        try:
            table = self.base_table.supplemented(dict(placed))
        except line_form.LineFormRefused as e:
            raise WriterFault("the name table refuses the texts' names: %s" % e)
        self.base_lines, self.base_table = self.base_lines + list(lines), table
        self.base_raw, self.base_names = list(raw_lines), placed
        self.rec = self.build()[0]

    def position(self):
        return len(self.base_lines) + len(self.rows) + 1

    def is_new(self, name):
        return name in dict(self.names)

    def second_birth(self, name):
        """-> None, or (the words, the line of the standing thing): the name table's refusal of a second birth (NameTable.supplemented, called with the typed name at the position that the writer gives, which is no standing position and which it supplies once). The table's one refusal ID_COLLISION is then 'the name is born already'; the standing line is looked up by the name afterwards."""
        try:
            self.rec.table.supplemented({name: self.position()})
        except line_form.LineFormRefused as e:
            if e.name == line_form.ID_COLLISION:
                standing = self.rec.table.births.get(name)
                if standing is None:
                    raise WriterFault("the name table refused a name that it does not hold: %s" % e)
                return ALREADY_BORN, standing
            if e.name in (line_form.BAD_NAME, line_form.GLYPH_IN_NAME):
                return "the name table refuses the typed name: %s" % e.reason, None
            raise WriterFault(str(e))
        return None

    def form_check(self, name, rows, at, actor=OWNER):
        """The one decider's form check on each new row turned into its act (loop.read_form and loop.read_value, called). A refused row writes nothing: WriteRefused names the check."""
        try:
            placed = loop.Placed(self.rec, self.rec.own_links(rows, at))
        except ValueError as e:                      # an own row that names a thing neither the write nor the record gives
            raise WriteRefused("form:own-row", str(e))
        for row in rows:
            act = act_of_row(row, name, at, actor)
            refusal = loop.read_form(act, placed, at) or loop.read_value(act, placed, at)
            if refusal is not None:
                raise WriteRefused(refusal["cite"], refusal["detail"])

    def plan(self, name, links=None):
        """-> (the rows of the write in the name form, the position of the first, [(name, position)] of the names the write births, grant_rows' Lay of what the write lays beside the birth rows, or None), when the write would be made; else WriteRefused. Reads only: no state moves.
        A PERSON's BARE LINE (links None) is the birth of an operation that a person creates: the write also lays the operation's own region on the operation axis and its grants, one for each class of the record, by grant_rows' one function from the record's own grants (AWIG-SW6E, the created operation opens; the plan list's ADDENDUM 53 and 56).
        A write that is given links (a replay of the copy's own write) lays none: the copy's own rows hold the grants that its making laid. The grants are the creation's consequence, as the kind link and the place link are: the ask is made on the birth rows, because the decider reads no scope, outcome, cite or decision row of a rule (loop.rule_write)."""
        at = self.position()
        rows = rows_of(name, links, self.rec.root)
        self.form_check(name, rows, at)
        refused = self.second_birth(name)
        if refused is not None:
            raise WriteRefused("second-birth" if refused[1] is not None else "name-table", refused[0], refused[1])
        births, lay = [(name, at)], None
        if links is None:
            try:
                lay = gr.grants_for(self.rec, name, at + len(rows))
            except gr.GrantRefused as e:
                raise WriteRefused(e.check, e.words)
            if lay is not None:
                rows, births = rows + lay.rows, births + lay.births
        return rows, at, births, lay

    def check(self, name, links=None):
        """-> the rows in the name form (the grants' rows after the birth rows, where the write lays grants) and the position of the first, when the write would be made; else WriteRefused. Reads only: no state moves."""
        rows, at, _births, _lay = self.plan(name, links)
        return rows, at

    def grants_read(self, rec, name, lay):
        """The record that the write made reads what the write laid as it was planned: the operation is a member of its own region on the operation axis (without that no grant that names it holds), and each grant's rule is told as one write over its lines, stands in force at the record's next line, and has the group's own object and target.
        THE ONE DECIDER DECIDES EACH GRANT's WRITE, ONCE, AT ITS OWN LINE: the record tells it (loop.Record.act_of_write at the draft row) as the act of the owner on the rule, with the rows that the decider reads of a rule's write (loop.rule_write), and loop.decide must ALLOW it, as the checker's classification of the same rows would. WriteRefused where one is not read, told or allowed; nothing then stays written (write takes the rows back)."""
        if lay is None:
            return
        at = rec.next_position()
        region, first, last = lay.region
        if not rec.member(name, name, rec.axis_name(lay.grants[0][0].op_axis), at=at):          # as the decider reads a scope that names the operation: the class is the operation, the coordinate is the operation
            raise WriteRefused("grant:not-read", "the record that the write made does not read the operation %s as a member of its own region %s (lines %d to %d)" % (name, region, first, last))
        for planned, first, last in lay.grants:
            write = rec.rule_write(planned.rule)
            scope = rec.scope_at(planned.rule, at)
            if write is None or write["line"] != first or write["lines"][-1] != last or scope is None or (scope.get("object"), scope.get("target")) != planned.key[:2]:
                raise WriteRefused("grant:not-read", "the record that the write made does not read the grant %s as the rule that was laid at lines %d to %d" % (planned.rule, first, last))
            told = rec.act_of_write(first)
            if told is None or told["form"] != loop.FORM_RULE or told["operation"] is None or told["object"] != planned.rule or not told["rows"]:
                raise WriteRefused("grant:not-told", "the record does not tell the write of the grant %s at line %d as the act of a rule" % (planned.rule, first))
            verdict = loop.decide({"actor": told["actor"], "operation": told["operation"], "object": told["object"], "target": told["target"], "at": first}, rec, told["rows"])
            if verdict["verdict"] != loop.ALLOW:
                raise WriteRefused("grant:refused", "the one decider refuses the write of the grant %s at line %d: %s by %s" % (planned.rule, first, verdict["cite"], verdict["by"]))

    def write(self, name, cite, links=None, now=None):
        """Make the rows of the new name in RAM after the checks; rebuild the decider's record. -> (the lines made, the position of the first). A created operation's grants are in the same write (plan); the rebuilt record must read each of them (grants_read), else nothing stays written."""
        rows, at, births, lay = self.plan(name, links)
        table = self.rec.table.supplemented(dict(births))
        when = now or clock()
        made = encode_rows(rows, table, cite, [when] * 3)
        kept = (len(self.rows), len(self.names), len(self.bare))
        self.rows += made
        self.names += births
        self.bare += [n for n, _p in births if n != name]
        try:
            rec = self.build()[0]
            self.grants_read(rec, name, lay)
            stored = self.store.put(at, made) if self.store is not None else None
        except Exception:
            del self.rows[kept[0]:]                  # a failed build, or a store that kept nothing whole, leaves the sitting's rows and names as they were; the record is set only after both
            del self.names[kept[1]:]
            del self.bare[kept[2]:]
            raise
        self.rec, self.stored = rec, stored
        self.last_grants = [(p.rule, first, last) for p, first, last in (lay.grants if lay is not None else ())]
        return made, at

    def end_detail(self):
        """the detail of an end row on a rule's object piece: the id of the record's existence parameter, then -0 (loop.end_detail's one form; the parameter's id is the Record's own, read from its table)."""
        if self.rec.existence is None:
            raise WriterFault("the record births no existence parameter: no end row can be formed")
        return "%s-0" % self.rec.existence

    def own_rows(self, row):
        """-> the rows of a one-row write that the decider and the form check take: a rule's own lifecycle rows (its draft, scope, region and decision rows) are told by the write of their rule and read by no one (loop.rule_write filters them), so a decision row gives none."""
        return [r for r in (row,) if plain(r["action"]) not in loop.RULE_ROWS]

    def stretch_scope(self, grant):
        """-> the scope (axis -> class) of the grant's last stretch in force, its end row included (rec.scope_at at the last line of the last stretch that region_query.segments_in_force names); None for a rule that has no closed stretch (never in force, or in force now)."""
        rows = self.rec.rows.get(grant)
        segments = rq.segments_in_force(rows, self.rec.cut) if rows else None
        if not segments or segments[-1][1][1] is None:
            return None
        return self.rec.scope_at(grant, segments[-1][1][1])

    def check_one(self, grant, ended, parts=None):
        """-> the one row in the name form and the position it would stand at, when the write would be made; else WriteRefused. Reads only: no state moves, no name is born or supplemented, and no second birth is asked.
        ended True: the end row (action approve-rule, its object the rule with the end detail, its target the rule). ended False: the put back's decision row (the same word, the plain rule), which the decider reads as in force again from the line after it; the typed four parts (actor, operation, object, target) are compared with the rule's own four scope rows of its last stretch in force, the first that differs is named, the rule's other scope rows are left as they stand."""
        at = self.position()
        if grant not in self.rec.table.births:
            raise WriteRefused("no-rule", NO_RULE)
        row = {"action": loop.DECIDE, "object": line_form.Detailed(grant, self.end_detail()) if ended else grant, "target": grant}
        if not ended:
            own = self.stretch_scope(grant)
            if own is None:
                raise WriteRefused("not-ended", NOT_ENDED)
            for axis, typed in zip(PLACES4, parts or ()):
                if own.get(axis) != typed:
                    raise WriteRefused("put-back-differs", DIFFERS % (axis, typed, own.get(axis)))
        try:
            placed = loop.Placed(self.rec, self.rec.own_links(self.own_rows(row), at))
        except ValueError as e:
            raise WriteRefused("form:own-row", str(e))
        for r in self.own_rows(row):
            act = act_of_row(r, grant, at)
            refusal = loop.read_form(act, placed, at) or loop.read_value(act, placed, at)
            if refusal is not None:
                raise WriteRefused(refusal["cite"], refusal["detail"])
        return row, at

    def write_one(self, grant, cite, ended, parts=None, now=None):
        """Make the ONE row of an end or a put back in RAM after its check; rebuild the decider's record. -> (the lines made, the position of the one). The counts of the rows and names are kept before the append and put back when the build fails, as write does."""
        row, at = self.check_one(grant, ended, parts)
        made = encode_rows([row], self.rec.table, cite, [now or clock()] * 3)
        kept = (len(self.rows), len(self.names))
        self.rows += made
        try:
            rec = self.build()[0]
            stored = self.store.put(at, made) if self.store is not None else None
        except Exception:
            del self.rows[kept[0]:]
            del self.names[kept[1]:]
            raise
        self.rec, self.stored = rec, stored
        return made, at

    def end_row(self, grant, cite, now=None):
        """THE END OF A GRANT: one decision row with the end detail (the cite is the gate's cite for the owner's REVOKE)."""
        return self.write_one(grant, cite, True, None, now)

    def decision_row(self, grant, cite, parts, now=None):
        """THE PUT BACK OF AN ENDED GRANT: one decision row, the rule's own name again (the thing re-created keeps its id); parts = the four typed parts, compared with the rule's own."""
        return self.write_one(grant, cite, False, parts, now)

    def asked(self, told, ask, rows):
        """THE ONE ASK of a written act: the told act is given its line, the record's next line, and the ask handed in by the caller is called ONCE as ask(record, told, line). -> the decider's verdict.
        The rows the decision is asked on (told['rows']) are the rows that the write makes, or this is the writer's fault and nothing is asked."""
        if told.get("rows") != rows:
            raise WriterFault("the rows that the decision is asked on are not the rows that the write makes")
        at = self.position()
        told["line"] = at
        return ask(self.rec, told, at)

    def finish(self, verdict, make):
        """-> Written: the verdict, and, where it allows, what make() writes; a WriteRefused of the checks, or a StoreRefused of the store, is kept in the answer and nothing stays written."""
        out = Written(verdict, self.position())
        if verdict["verdict"] != "ALLOW":
            return out
        try:
            self.last_grants = []
            out.made, out.at = make()
            out.stored = self.stored
            out.grants = list(self.last_grants)
        except WriteRefused as e:
            out.refusal = e
        except StoreRefused as e:
            out.store_refused = e.answer
        return out

    def write_create(self, told, ask, links=None, now=None):
        """THE ASKED WRITE OF A NEW NAME (CREATE-OP NAME NAME): ask once with the birth rows, then, where the decider allows, check and write them. told = the told act, its object the name, its rows the rows of the write (rows_of(name, links))."""
        name = plain(told["object"])
        verdict = self.asked(told, ask, rows_of(name, links, self.rec.root))
        return self.finish(verdict, lambda: self.write(name, verdict["cite"], links, now))

    def write_end(self, told, ask, grant, now=None):
        """THE ASKED END OF A GRANT (REVOKE): ask once with no rows (the one row written is the decision row), then, where the decider allows, check and write the end row."""
        verdict = self.asked(told, ask, [])
        return self.finish(verdict, lambda: self.write_one(grant, verdict["cite"], True, None, now))

    def write_put_back(self, told, ask, grant, parts, now=None):
        """THE ASKED PUT BACK OF AN ENDED GRANT (GRANT): ask once with no rows, then, where the decider allows, check the typed parts against the rule's own and write the decision row."""
        verdict = self.asked(told, ask, [])
        return self.finish(verdict, lambda: self.write_one(grant, verdict["cite"], False, parts, now))

    def made_details(self, operation, at, made):
        """AWIG-SW6E PART LF-1 STEP 5 (design/87 ADDENDUM 5): THE MADE DETAILS of a SYSTEM act, as the entry of the code that makes the act hands them: [(name, value text)], one for each name that the operation's declaration rows say MADE below the line `at`, no other and none missing.
        A name's id is the id of the thing that its own declaration row names (the row is read at its line, so a spelling that two things share is told apart); a value is a hash's text ('sha256:...') as it stands, or a word that one thing of the record is (written as that thing's id).
        -> the details as the written form holds them: [<the input's id>-<the value>]. A made name that is not declared, a declared name that is not handed, or a value the form cannot hold is the writer's refusal."""
        declared = {}
        for pos, kind, name, extra in self.rec.input_rows.get(operation, ()):
            if pos < at and kind == "declare" and extra == "made":
                declared.setdefault(name, pos)
        given = [n for n, _v in made]
        if sorted(given) != sorted(declared) or len(set(given)) != len(given):
            raise WriteRefused("form:made-names", "the operation %s declares the made names %s below line %d and the entry hands %s" % (operation, sorted(declared), at, sorted(given)))
        table = self.rec.table
        out = []
        for name, value in made:
            raw = line_form.decode_line(self.rec.lines[declared[name] - 1], table)[0]["target"].value
            if not isinstance(value, str) or not value or any(c in line_form.DETAIL_FORBIDDEN for c in value):
                raise WriteRefused("form:made-value", "the made value of %s is no text the form can hold" % name)
            if not value.startswith("sha256:"):
                found = table._candidates(value)
                if len(found) != 1:
                    raise WriteRefused("form:made-value", "the made value %r of %s is neither a hash nor one thing of the record" % (value, name))
                value = table.id_of(found[0])
            out.append("%s-%s" % (table.id_of(raw), value))
        return out

    def input_details(self, operation, values, at, chain, actor=None, labels=None):
        """AWIG-SW6E PART 5 SITTING 1 (design/87 ADDENDUM 3, K1 and K2): THE TOLD DETAILS of a live act: [(field, detail text)], one for each input that the act tells (`values` = {input: value}) and that the record's own declare-input rows give the operation below the line `at` with a landing that is a detail.
        The field and the text are the CHAIN's, HANDED IN by the entry as the ask is (`chain` = the chain's lift: its input_field and its input_detail_text, the ONE function of a detail's text that the measure's lay of a recorded act calls too): this writer imports no module of the chain's tools (EN-1, archi's [A3]).
        A coordinate is the detail of its field, a qualifying input the detail of the ACTION. The written order is the declaration's. A name that the operation does not declare, a name that a MADE row says the code makes, or a value the fold cannot write is the writer's refusal, never a detail left out.
        A name that no declare-input row gives a landing is no detail (a told name with no landing stands nowhere).
        R22 (archi's rows of 12 Dec, board :13579): with `labels` (a list that the caller hands), a word that an input carries and that no birth row holds is not refused: the chain's free_words names it, the list takes it (in order), and its detail names the label by the id it will have, the line `at` and the lines after it (the label's birth rows come BEFORE the act's row, write_system_row); with none handed the word is refused as before."""
        if chain is None:
            raise WriterFault("the entry hands no fold of a detail's text: the told inputs of an act are not written")
        inputs, _stamped = self.rec.inputs_at(operation, at)
        for k in values:
            if k not in inputs:
                raise WriteRefused("form:undeclared-input", "%s declares no input %s below line %d" % (operation, k, at))
            if "made" in inputs[k]["landings"]:
                raise WriteRefused("form:made-told", "%s declares %s as MADE: a value handed in under it is refused" % (operation, k))
        table = self.rec.table
        if getattr(self.rec, "input_rows", None) is not None:          # the operation's own default rows stand before any slot is filled (the reader's R9): a name that the act does not tell and that a default row gives is laid with its default (the acting actor where the default is the actor's word), so that the rows of the act hold what the act is
            from tools.constitution import derivation_reader as dr          # run only: the decider package's own reading of the default rows
            dflt = dr.defaults_of(self.rec).get(operation, {})
            values = dict(values)
            for k, v in dflt.items():
                if k in inputs and k not in values and "made" not in inputs[k]["landings"]:
                    values[k] = actor if v == dr.ACTOR_DEFAULT else v
                    if values[k] is None:
                        del values[k]

        free = chain.free_words(table, [(k, chain.input_field(inputs[k]["landings"]), values[k]) for k in inputs if k in values]) if labels is not None else []          # R22: the words with no birth row, each born as a label before the act's row
        tl = table.supplemented(dict((w, at + i) for i, w in enumerate(free))) if free else table
        line = at + len(free)
        if labels is not None:
            labels.extend(free)

        def resolve(n):
            c = tl._candidates(n) if isinstance(n, str) else []
            return n if len(c) == 1 and tl.births[c[0]] < line else None
        out = []
        for k in inputs:
            if k not in values:
                continue
            field = chain.input_field(inputs[k]["landings"])
            if field is None:
                continue
            text, why = chain.input_detail_text(k, values[k], resolve, tl)
            if why:
                raise WriteRefused("form:input-value", "the value of %s cannot be written as a detail: %s" % (k, why))
            out.append((field, text))
        return out

    def write_system_row(self, operation, obj, cite, now=None, made=None, told_details=(), labels=()):
        """Make the ONE act row of a SYSTEM act in RAM after its form check: the act's row (actor SYSTEM, the operation as the action word, the object, the cite of the verdict) and no other row; rebuild the decider's record, store the row as one file when a store stands. -> (the lines made, the position of the one).
        The counts of the rows and names are kept before the append and put back when the build or the store fails, as write_one does. The object is a thing of the record already (the decider's form check refuses a thing that is not)."""
        at = self.position()
        row = {"action": operation, "object": obj}
        details = self.made_details(operation, at, made) if made else []          # LF-1 STEP 5: the made details of the act, handed by the entry of the code that makes it and by no other entry
        told_rows = [(f, t) for f, t in told_details]          # AWIG-SW6E PART 5: the told inputs' details (input_details): each on its own field, the first on the act's row when it has none, else on a restating row
        try:
            placed = loop.Placed(self.rec, self.rec.own_links([], at))
        except ValueError as e:
            raise WriteRefused("form:own-row", str(e))
        act = {"actor": SYSTEM, "operation": operation, "object": obj, "target": obj, "at": at}
        refusal = loop.read_form(act, placed, at) or loop.read_value(act, placed, at)
        if refusal is not None:
            raise WriteRefused(refusal["cite"], refusal["detail"])
        slots = [("action", d) for d in details] + told_rows
        rows = [dict(row)] + [dict(row) for _d in slots[1:]]          # the first detail stands on the act's row, each further one on a restating row of the same act (design/87 [L2]: a row carries one detail)
        for r, (f, d) in zip(rows, slots):
            if f == "target":
                raise WriteRefused("form:target-input", "the act row of the SYSTEM bears no target: an input that lands in the target has no row to stand on")
            r[f] = line_form.Detailed(operation if f == "action" else obj, d)
        table = self.rec.table
        births = self.label_rows(labels)
        if births:          # R22: each label is born by ONE birth row before the act's row, at the line its detail names (input_details), as the act's own rows
            table = table.supplemented(dict((w, at + i) for i, w in enumerate(labels)))
        made = encode_rows(births + rows, table, cite, [now or clock()] * 3, SYSTEM)
        kept = (len(self.rows), len(self.names))
        self.names += [(w, at + i) for i, w in enumerate(labels)]
        self.rows += made
        try:
            rec = self.build()[0]
            stored = self.store.put(at, made) if self.store is not None else None
        except Exception:
            del self.rows[kept[0]:]
            del self.names[kept[1]:]
            raise
        self.rec, self.stored = rec, stored
        return made, at

    def label_rows(self, labels):
        """R22: the birth rows of the labels of an act's input words (one CREATE-INFO row each, the word its object): the act's own rows, written before its row; none for no label"""
        if not labels:
            return []
        act = next((n for n in (CREATE_INFO, CREATE_OP) if n in self.rec.table.births), None)
        if act is None:
            raise WriterFault("the record holds no word of a birth that a label could stand on")
        return [{"action": act, "object": w} for w in labels]

    def write_system(self, told, ask, now=None, made=None, inputs=None, chain=None):
        """THE SYSTEM's ENTRY (AWIG-SW6E PART ST-1): the asked write of ONE act row of the SYSTEM, told by its operation (the start's attestation of the engine). Ask once with no own rows (the one row written is the act's row), then, where the decider allows, check and write it.
        The entry takes an act of the actor SYSTEM only: an act of any other actor, a typed line's among them (the shell's told acts are the owner's), is refused as the writer's fault and nothing is asked."""
        if told.get("actor") != SYSTEM:
            raise WriterFault("the SYSTEM's entry takes an act of the SYSTEM only")
        operation, obj = told["operation"], plain(told["object"])
        labels = []
        told_details = self.input_details(operation, inputs, self.position(), chain, told.get("actor"), labels) if inputs else []          # AWIG-SW6E PART 5: the told inputs of the act are rows, written by the one writer; R22: a word with no birth row is born as a label, the act's own row before its row
        if told_details:
            told["details"] = list(told_details)          # the ask hands them to the decider's readers of the operation's own checks
        told["rows"] = self.label_rows(labels)          # R22: the labels are the act's own rows (none: the rows the write makes before the act's row are none)
        verdict = self.asked(told, ask, told["rows"])
        return self.finish(verdict, lambda: self.write_system_row(operation, obj, verdict["cite"], now, made, told_details, labels))

    def birth_action(self, thing):
        """-> the action word and the actor of the birth row of a thing of the record (the creating write's act and its hand), or None for a name with no birth row in the record's lines."""
        at = self.rec.table.births.get(thing)
        if at is None or not line_form.FIRST_POSITION <= at <= len(self.rec.lines):
            return None
        row = line_form.decode_line(self.rec.lines[at - 1], self.rec.table)[0]
        return plain(row["action"]), row.get("actor")

    def told_program_act(self, rows, birth, actor):
        """AWIG-SW6E PART 5 SITTING 2b: -> (the told act of a program's row, the thing it is on). The act is the one that the decider's own tell gives the row (loop.py Record.act_of_write): a birth row is the act of its birth, its action word on the new thing; a row of a thing that this record's creating write of the same hand births (its link, its value row) is a row of that write, the SAME act on the thing. A row of a thing with no creating write of this hand is refused by name (the decider would tell it as an act of its own, which this entry does not make)."""
        first = rows[0]
        if birth is not None:
            return {"actor": actor, "operation": plain(first["action"]), "object": birth, "target": birth, "rows": [], "line": None, "form": None}, birth
        thing = plain(first["object"])
        made = self.birth_action(thing)
        if made is None or made[1] != actor or not (isinstance(made[0], str) and made[0].startswith("CREATE-") and made[0] != KIND_LINK):
            raise WriteRefused("no-creating-write", "the thing %s is born by no creating write of %s in this record: a row on it is no row of an act that this entry tells" % (thing, actor))
        return {"actor": actor, "operation": made[0], "object": thing, "target": thing, "rows": [], "line": None, "form": None}, thing

    def write_program_row(self, ask, rows, own, birth=None, now=None, actor=OWNER):
        """THE ENTRY OF A PROGRAM's ROW (AWIG-SW6E PART 5 SITTING 2b; archi's RL8): the asked write of ONE act of the person who runs a program. `rows` = the rows that the act writes, in the name form (a birth: the birth row first, then the links that the thing is born with; any other act: its one row); `own` = the rows of them that the decider takes as the act's own rows (a birth's rows, a link row; a value row is none: loop.py own_links reads no value row);
        `birth` = the new name when the first row births it. Ask ONCE at the record's next line, as ask(record, told, line); where the decider allows, check (a birth: the form check of each row, the name table's refusal of a second birth) and write the rows in RAM, the record grown by them, and, with a store, as one file. -> Written (.verdict, .made, .at, .refusal, .store_refused): a verdict that refuses writes nothing."""
        told, _thing = self.told_program_act(rows, birth, actor)
        told["rows"] = [dict(r) for r in own]
        at = self.position()
        told["line"] = at
        verdict = ask(self.rec, told, at)
        return self.finish(verdict, lambda: self.write_program_rows(rows, verdict["cite"], birth, now, actor))

    def write_program_rows(self, rows, cite, birth=None, now=None, actor=OWNER):
        """Make the rows of one allowed act of a program in RAM after the checks; rebuild the decider's record (grown by the rows); store them as one file when a store stands. The counts of the rows and names are kept before the append and put back when the build or the store fails, as write does. -> (the lines made, the position of the first)."""
        at = self.position()
        table = self.rec.table
        if birth is not None:
            self.form_check(birth, rows, at, actor)
            refused = self.second_birth(birth)
            if refused is not None:
                raise WriteRefused("second-birth" if refused[1] is not None else "name-table", refused[0], refused[1])
            table = table.supplemented({birth: at})
        made = encode_rows(rows, table, cite, [now or clock()] * 3, actor)
        kept = (len(self.rows), len(self.names))
        self.rows += made
        if birth is not None:
            self.names.append((birth, at))
        try:
            rec = self.build()[0]
            stored = self.store.put(at, made) if self.store is not None else None
        except Exception:
            del self.rows[kept[0]:]
            del self.names[kept[1]:]
            raise
        self.rec, self.stored = rec, stored
        return made, at

    def grown_record(self, table):
        """SW6E PART GR-1 (design/86 F1, F5): -> the Record that loop.Record.grown gives over the rows laid since the Record the writer holds (self.rec), or None where it cannot, and then build makes the Record whole. `table` = the names table of the longer lines (the build function's own).
        None where: the held Record is not the one of this writer's own lines (its lines are no prefix of the base lines and the sitting's rows, or it is no axis_ids Record) or it holds all the rows already; or Record.grown REFUSES BY NAME (GrowRefused), the name then kept in self.refusals. The held Record is never changed (grown makes another), so a write that is taken back leaves it as it was."""
        held, base = self.rec, self.base_lines
        if not isinstance(held, loop.Record) or held.axis_ids is not True or not len(base) <= len(held.lines) < len(base) + len(self.rows):
            return None
        k = len(held.lines) - len(base)
        if held.lines[:len(base)] != base or held.lines[len(base):] != self.rows[:k]:
            return None
        try:
            rec = held.grown(self.rows[k:], table)
        except loop.GrowRefused as e:
            self.refusals.append(e.name)
            return None
        self.grown_count += 1
        return rec

    def sitting_table(self):
        """-> the decider's names table over the base and the names that the sitting births, in order. Kept: a table is a copy of the whole map of names (a long copy), so it is made again only for a name that is new, never for a write that births none (a program's rows are many and birth few: AWIG-SW6E PART 5 SITTING 2b). A write that was taken back (the names fewer than the table's) makes it again from the base."""
        kept = self.__dict__.get("_sitting_table")
        n = len(self.names)
        if kept is not None and kept[0] is self.base_table and kept[1] <= n and kept[2] == self.names[:kept[1]]:
            table, done = kept[3], kept[1]
        else:
            table, done = self.base_table, 0
        for name, pos in self.names[done:]:
            table = table.supplemented({name: pos})
        self.__dict__["_sitting_table"] = (self.base_table, n, list(self.names), table)
        return table

    def build(self, reader=None, record=True):
        """THE ONE BUILD FUNCTION: the two records over the copy's lines and the sitting's rows, the new names in both tables (the decider's with the typed name, the reader's with the kind prefix). reader = the reader's (lines, names table) of the copy alone, or None.
        -> (the decider's Record, or None when record is False; the reader's lines with the sitting's rows; the reader's names table); the last two are None when no reader is given. The reader's Record is built by the caller, when a view is read."""
        rec = None
        if record:
            table = self.sitting_table()
            rec = self.grown_record(table)
        if record and rec is None:
            rec = loop.Record(self.base_lines + self.rows, table, axis_ids=True)
            self.whole_count += 1
        if reader is None:
            return rec, None, None
        lines, rtable = reader
        for name, pos in self.base_names:                                        # the texts' names: one spelling in the two tables (blob: is no kind prefix)
            rtable = rtable.supplemented({name: pos})
        bare = set(self.bare)
        for name, pos in self.names:
            rtable = rtable.supplemented({(name if name in bare else OP_PREFIX + name): pos})          # a grant's rule and its two regions are spelled as the copy spells them: with no kind prefix
        return rec, list(lines) + self.base_raw + self.rows, rtable


class ProgramEntry(object):
    """THE ENTRY THAT A PROGRAM's MACHINE WRITES BY (AWIG-SW6E PART 5 SITTING 2b, item (6)): the one writer, the ask of its caller, and the hand of the rows (`actor`: the person who runs the program, never the program's run and never the SYSTEM). The machine holds no counter of lines and no list of rows of its own that the record does not hold: it asks this object for the line of the next row (position), the spelling of a thing's name (spell), and gives it the rows of ONE act to decide and write (write).
    `settle` (or None) is called with the Written of each stored act, so that the caller's own reading of the record (the shell's) is the record that the writer holds. A row that the decider or the checks refuse is not stored: write raises RowRefused."""

    def __init__(self, writer, ask, actor=OWNER, settle=None):
        self.writer, self.ask, self.actor, self.settle = writer, ask, actor, settle
        self.decisions = []          # AWIG-SW6E PART 5N: (the count of the rows, the one decider's cite) of each act stored since the last take_decisions, in order: the shell's line of a step's decisions reads them

    def position(self):
        return self.writer.position()

    def spell(self, column, position):
        """-> the text that the record's names table writes for the thing born at `position` in `column`."""
        return self.writer.rec.table.spell(column, position)

    def write(self, rows, own, birth=None, now=None):
        """-> (the lines made, the line of the first). Raises RowRefused for a row that is not stored."""
        out = self.writer.write_program_row(self.ask, rows, own, birth, now, self.actor)
        if out.verdict["verdict"] != "ALLOW" or out.refusal is not None or out.store_refused is not None or out.made is None:
            raise RowRefused(out.verdict, out.refusal, out.store_refused)
        self.decisions.append((len(out.made), out.verdict["cite"]))
        if self.settle is not None:
            self.settle(out)
        return out.made, out.at

    def take_decisions(self):
        """-> [(count of rows, cite)] of the acts stored since the last call, in the order they were decided; the list is then empty."""
        got, self.decisions = self.decisions, []
        return got
