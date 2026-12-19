#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a small pure tool that writes one row of the translated founding pack as one text
# line in the owner's ruled written form, columns in a declared order separated by a space, ids written z. and a base62 birth number, times in 13 marks, a tab only when a payload follows,
# and reads the line back to the same row; it opens no file of the record, builds no chain, signs nothing and runs over a scratch copy only). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""line_form.py - THE WRITER AND READER OF THE NEW WRITTEN FORM (AWIG-REFOUND-S5): a pure module of functions. It opens no file, writes none, and decides no birth.

THE FORM (design/76 7.6 and paper two section 4, as ruled at board :8152 :8155 :8175 :8182):
    a row is ONE LINE. Its pieces, separated by one space, are: the actor, the action, the object, the target, the rule cited, then the record time, the submission time and the
    occurrence time. A row AFTER the sealing row has four more pieces: the previous hash and the actor's, the store's and the system's signature (12 pieces, not 8). Which of the
    two a line has follows from its place against the sealing row and is never stored: the reader is told (sealed=True/False), and a line of any other count is refused by name.
    One TAB, written ONLY when a payload follows; then the payload as ONE JSON object with no spaces outside quoted text; then the new line. A line with no payload has no tab;
    an empty payload {} is refused as a form of no payload.
    Every name is written as its id: z. then the base62 birth number (digits, capitals, small letters; shortest, no leading zero). The glyphs: the underscore for empty, the
    exclamation for NOT, the colon for the one detail, the hyphen joining a kind mark to an id, the semicolon for a list. Times are the 13 marks of tools/refound/time_codec.py.

THE NAMES. names_to_ids(rows) counts positions from 1, EQUAL TO THE RECORD'S seq (a thing's id IS the position of the row that brought it into the record). A name is born by
    the first row whose OBJECT is that exact string, or the string carrying one of the declared old kind prefixes (KIND_PREFIXES; the old naming's op:, view: and the rest, printed
    from the pack by the unit's A0). A name that resolves under no prefix and is no object is UNBORN: it is LISTED (NameTable.unborn) and never given a birth, and a row that uses
    one is refused by name. This module chooses no birth for any name. NameTable.supplemented(extra) returns a new table with names the CALLER places (crafted rows, or a labelled
    what-if); the table built from rows is never altered.

THE GLYPHS. A name is never written in a line (its id is), so a name may hold the hyphen, colon and underscore the old names carry; it may not hold a separator (space, tab, new
    line, carriage return) or the exclamation or the semicolon, and a name that does is refused by name and reported, never escaped. A time piece may hold none of the form's marks.
    A detail may hold no separator, underscore, exclamation or semicolon.
"""
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("awigos_refound_time_codec", os.path.join(HERE, "time_codec.py"))
time_codec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(time_codec)

FIRST_POSITION = 1
ID_FAMILY = "z."
ALPHABET = time_codec.ALPHABET
BASE = len(ALPHABET)
ID_FAMILIES = ("z.", "t.")      # the families of an id, defined here and nowhere else; ID_FAMILY is the one id_text writes
ID_PATTERN = r"(?<![\w.])(?:%s)[%s]+" % ("|".join(re.escape(f) for f in ID_FAMILIES), re.escape(ALPHABET))      # an id token: a family then base62 marks, not inside a longer word
ID_MASK_PATTERN = r"(?:%s|(?<![\w.])(?:%s))([%s]+)" % (re.escape(ID_FAMILY), "|".join(re.escape(f) for f in ID_FAMILIES if f != ID_FAMILY), re.escape(ALPHABET))      # a scan for the marks of an id (one group): the family ID_FAMILY wherever it stands, every other family only when no word mark or dot stands before it
EMPTY = "_"
NOT = "!"
DETAIL = ":"
JOIN = "-"
LISTMARK = ";"
TAB = "\t"
SEPARATORS = " \t\n\r"
GLYPHS = EMPTY + NOT + DETAIL + JOIN + LISTMARK
NAME_FORBIDDEN = SEPARATORS + NOT + LISTMARK
DETAIL_FORBIDDEN = SEPARATORS + EMPTY + NOT + LISTMARK
KIND_PREFIXES = ("grant:", "intake:", "op:", "pack:", "space:", "system:", "view:", "window:")
COLUMNS = ("actor", "action", "object", "target", "rule_cited")
ROW_KEYS = COLUMNS + ("payload",)
TIME_PIECES = 3
PIECES_PLAIN = len(COLUMNS) + TIME_PIECES
PIECES_SEALED = PIECES_PLAIN + 4
REQUIRED_COLUMNS = ("actor", "action")
# which marks a column may carry: n NOT, d the one detail, k a kind mark joined to the id, l a list
MARKS_OF = {"actor": "ndk", "action": "ndk", "object": "ndl", "target": "ndl", "rule_cited": "l"}

# the names of the refusals (the exact words a caller or a test reads from LineFormRefused.name)
GLYPH_IN_NAME = "glyph-in-name"
BAD_NAME = "bad-name"
GLYPH_IN_DETAIL = "glyph-in-detail"
GLYPH_IN_TIME = "glyph-in-time"
UNBORN_NAME = "unborn-name"
AMBIGUOUS_NAME = "ambiguous-name"
SPELLING_NOT_IN_TABLE = "spelling-not-in-table"
ID_COLLISION = "id-collision"
UNKNOWN_FIELD = "unknown-field"
NOT_A_ROW = "not-a-row"
REQUIRED_EMPTY = "required-piece-empty"
MARK_NOT_ALLOWED = "mark-not-allowed-in-column"
LIST_TOO_SHORT = "list-of-fewer-than-two"
EMPTY_LIST_MEMBER = "empty-list-member"
EMPTY_PIECE = "empty-piece"
WRONG_PIECE_COUNT = "wrong-piece-count"
BAD_ID = "bad-id"
UNKNOWN_ID = "unknown-id"
BAD_TIME = "bad-time-triple"
BAD_CHAIN = "bad-chain-pieces"
EMPTY_PAYLOAD = "empty-payload-object"
PAYLOAD_NOT_OBJECT = "payload-not-an-object"
PAYLOAD_NOT_COMPACT = "payload-not-compact"
PAYLOAD_MISSING = "payload-missing-after-tab"
MORE_THAN_ONE_LINE = "more-than-one-line"
NOT_A_TEXT = "not-a-text"
BAD_NESTING = "bad-nesting-of-marks"


class LineFormRefused(ValueError):
    """A refusal; .name is one of the names above, never a guess. .listing holds the names or lines a refusal reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = listing or []


# ---------------------------------------------------------------------------------------------------------------------------------- the marks a field may carry (crafted or decoded)

class _Wrap(object):
    __slots__ = ("value", "extra")

    def __eq__(self, other):
        return type(self) is type(other) and self.value == other.value and self.extra == other.extra

    def __ne__(self, other):
        return not self == other

    def __hash__(self):
        return hash((type(self).__name__, repr(self.value), self.extra))

    def __repr__(self):
        return "%s(%r%s)" % (type(self).__name__, self.value, "" if self.extra is None else ", %r" % (self.extra,))


class Not(_Wrap):
    """NOT: the exclamation before the field's piece."""

    def __init__(self, value):
        self.value = value
        self.extra = None


class Detailed(_Wrap):
    """The one attached detail: the colon and the detail text straight after the field's value."""

    def __init__(self, value, detail):
        self.value = value
        self.extra = detail


class Kind(_Wrap):
    """A kind mark joined to an id by the hyphen (the kind's id, the hyphen, the id)."""

    def __init__(self, kind, value):
        self.value = value
        self.extra = kind


# ---------------------------------------------------------------------------------------------------------------------------------- ids

def to_base62(n):
    """The shortest base62 text of a non-negative integer (digits, capitals, small letters). 0 is "0"."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise LineFormRefused(BAD_ID, "a position is a non-negative integer: %r" % (n,))
    out = []
    while True:
        n, r = divmod(n, BASE)
        out.append(ALPHABET[r])
        if not n:
            break
    return "".join(reversed(out))


def id_text(position, family=ID_FAMILY):
    """The family then the base62 birth number; a family outside ID_FAMILIES is refused by name, as parse_family refuses it."""
    if family not in ID_FAMILIES:
        raise LineFormRefused(BAD_ID, "not a family of an id (%s): %r" % (" or ".join(ID_FAMILIES), family))
    return family + to_base62(position)


def parse_family(text):
    """(the family, the position) an id text names; refuses by name any text that is not exactly a family of ID_FAMILIES and a base62 number with no leading zero."""
    family = next((f for f in ID_FAMILIES if isinstance(text, str) and text.startswith(f)), None)
    if family is None or len(text) == len(family):
        raise LineFormRefused(BAD_ID, "not an id (%s and a base62 number): %r" % (" or ".join(ID_FAMILIES), text))
    digits = text[len(family):]
    if digits[0] == "0" or any(c not in ALPHABET for c in digits):
        raise LineFormRefused(BAD_ID, "not an id (%s and a base62 number with no leading zero): %r" % (" or ".join(ID_FAMILIES), text))
    n = 0
    for c in digits:
        n = n * BASE + ALPHABET.index(c)
    return family, n


def parse_id(text):
    """The position an id text names, in any family of ID_FAMILIES; refuses by name any other text."""
    return parse_family(text)[1]


# ---------------------------------------------------------------------------------------------------------------------------------- the names table

def _check_name(name):
    """-> None, or (the refusal's name, the reason) for a name that cannot be a name of this form."""
    if not isinstance(name, str) or not name:
        return (BAD_NAME, "not a non-empty text: %r" % (name,))
    bad = sorted(set(c for c in name if c in NAME_FORBIDDEN))
    if bad:
        return (GLYPH_IN_NAME, "holds %s" % ", ".join(repr(c) for c in bad))
    return None


class NameTable(object):
    """names <-> positions. births: canonical name -> position (the first row whose object is that name); spellings: (column, position) -> the text the column writes (when it
    writes the name without its kind prefix); unborn: [(column, name, rows)] in order of first use; ambiguous: [(column, name, reason)]; families: canonical name -> the family of its id (a name not
    in the map has ID_FAMILY)."""

    def __init__(self, births, spellings, unborn, ambiguous, families=None):
        self.births = dict(births)
        self.families = dict(families) if families else {}
        self.spellings = dict(spellings)
        self.unborn = list(unborn)
        self.ambiguous = list(ambiguous)
        self.names = dict((p, n) for n, p in self.births.items())
        self._ambiguous_keys = set((c, n) for c, n, _ in self.ambiguous)
        if len(self.names) != len(self.births):
            raise LineFormRefused(ID_COLLISION, "two names share one position")

    def id_of(self, name):
        return id_text(self.births[name], self.families.get(name, ID_FAMILY))

    def _candidates(self, name):
        found = []
        if name in self.births:
            found.append(name)
        for p in KIND_PREFIXES:
            if p + name in self.births:
                found.append(p + name)
        return found

    def resolve(self, column, name):
        """-> the position of a name used in a column. Refuses by name an unborn or ambiguous name and a spelling the table would not give back."""
        bad = _check_name(name)
        if bad:
            raise LineFormRefused(bad[0], "the name in %s %s" % (column, bad[1]), [name])
        if (column, name) in self._ambiguous_keys:
            raise LineFormRefused(AMBIGUOUS_NAME, "the name %r in %s resolves under more than one birth" % (name, column), [name])
        cands = self._candidates(name)
        if not cands:
            raise LineFormRefused(UNBORN_NAME, "the name %r in %s has no birth row" % (name, column), [name])
        if len(cands) > 1:
            raise LineFormRefused(AMBIGUOUS_NAME, "the name %r in %s resolves under %s" % (name, column, cands), [name])
        pos = self.births[cands[0]]
        if self.spell(column, pos) != name:
            raise LineFormRefused(SPELLING_NOT_IN_TABLE, "the column %s would give %r back for %r, not %r" % (column, self.spell(column, pos), cands[0], name), [name])
        return pos

    def spell(self, column, position):
        """The text a column writes for the thing born at position."""
        if position not in self.names:
            raise LineFormRefused(UNKNOWN_ID, "no thing is born at position %d" % position)
        return self.spellings.get((column, position), self.names[position])

    def require_all_born(self):
        """For a caller that wants the strict answer: refuses by name (unborn-name, listing every name and its column) when any name is unborn, and (ambiguous-name) when any is ambiguous."""
        if self.unborn:
            raise LineFormRefused(UNBORN_NAME, "%d name(s) have no birth row; none is given one" % len(self.unborn), ["%s %s (%d rows)" % (c, n, k) for c, n, k in self.unborn])
        if self.ambiguous:
            raise LineFormRefused(AMBIGUOUS_NAME, "%d name(s) resolve under more than one birth" % len(self.ambiguous), ["%s %s: %s" % (c, n, why) for c, n, why in self.ambiguous])

    def supplemented(self, extra):
        """A NEW table with the names the caller places ({name: position}). The caller chooses; this module does not. Refused: a clash with a name or position already born, or
        a position placed twice. The names it now resolves leave the unborn list."""
        births = dict(self.births)
        placed = {}
        for name, pos in sorted(extra.items(), key=lambda kv: kv[1]):
            bad = _check_name(name)
            if bad:
                raise LineFormRefused(bad[0], "the supplied name %s" % bad[1], [name])
            if isinstance(pos, bool) or not isinstance(pos, int) or pos < FIRST_POSITION:
                raise LineFormRefused(ID_COLLISION, "the supplied position of %r is not a position: %r" % (name, pos))
            if name in births or pos in self.names or pos in placed:
                raise LineFormRefused(ID_COLLISION, "the supplied name %r or position %d is already born or supplied twice" % (name, pos))
            births[name] = pos
            placed[pos] = name
        out = NameTable(births, self.spellings, [], self.ambiguous, self.families)
        out.unborn = [(c, n, k) for (c, n, k) in self.unborn if not out._candidates(n)]
        return out

    def to_tsv(self):
        """name TAB id TAB row (the position of the row that births it) TAB as_written (the column and the text, when a column writes the name without its kind prefix), one line per thing,
        in birth order. A name holds no tab (refused at the table's building)."""
        out = ["name\tid\trow\tas_written\n"]
        by_pos = {}
        for (col, pos), text in sorted(self.spellings.items()):
            by_pos.setdefault(pos, []).append("%s=%s" % (col, text))
        for name, pos in sorted(self.births.items(), key=lambda kv: kv[1]):
            out.append("%s\t%s\t%d\t%s\n" % (name, self.id_of(name), pos, ";".join(by_pos.get(pos, []))))
        return "".join(out)


def row_names(row):
    """[(column, name)] for every name the five columns of a row use (a list or a wrapped field gives each member; the empty mark gives none)."""
    out = []
    for col in COLUMNS:
        for n in _names_of(row.get(col)):
            out.append((col, n))
    return out


def _names_of(v):
    if v is None:
        return []
    if isinstance(v, (Not, Detailed)):
        return _names_of(v.value)
    if isinstance(v, Kind):
        return [v.extra] + _names_of(v.value)
    if isinstance(v, (list, tuple)):
        out = []
        for m in v:
            out += _names_of(m)
        return out
    return [v]


def names_to_ids(rows):
    """Each row's object is a name born at the position of the first row carrying it (positions count from FIRST_POSITION = 1, equal to the record's seq). Returns a NameTable that
    lists the unborn names (never given a birth) and the ambiguous ones. Refuses by name (glyph-in-name, listing every offender) a name holding a separator, the exclamation or the semicolon."""
    rows = list(rows)
    for i, r in enumerate(rows, FIRST_POSITION):
        if not isinstance(r, dict):
            raise LineFormRefused(NOT_A_ROW, "row %d is not a mapping" % i)
    births = {}
    offenders = []
    for i, r in enumerate(rows, FIRST_POSITION):
        o = r.get("object")
        if isinstance(o, str) and o not in births:
            births[o] = i
        for col, n in row_names(r):
            bad = _check_name(n)
            if bad:
                offenders.append((bad[0], "row %d %s %r %s" % (i, col, n, bad[1])))
    if offenders:
        which = GLYPH_IN_NAME if any(k == GLYPH_IN_NAME for k, _ in offenders) else BAD_NAME
        raise LineFormRefused(which, "%d name(s) cannot be names of this form; none is escaped" % len(offenders), [t for _, t in offenders])
    base = NameTable(births, {}, [], [])
    spell_seen = {}
    unborn = {}
    ambiguous = {}
    for i, r in enumerate(rows, FIRST_POSITION):
        for col, n in row_names(r):
            cands = base._candidates(n)
            if not cands:
                key = (col, n)
                unborn[key] = unborn.get(key, [i, 0])
                unborn[key][1] += 1
            elif len(cands) > 1:
                ambiguous[(col, n)] = "resolves under %s" % cands
            else:
                spell_seen.setdefault((col, births[cands[0]]), set()).add(n)
    spellings = {}
    for (col, pos), texts in spell_seen.items():
        canon = [n for n, p in births.items() if p == pos][0]
        if len(texts) > 1:
            for t in texts:
                ambiguous[(col, t)] = "column %s writes the thing %r in %d spellings %s" % (col, canon, len(texts), sorted(texts))
        elif next(iter(texts)) != canon:
            spellings[(col, pos)] = next(iter(texts))
    unborn_list = [(c, n, k[1]) for (c, n), k in sorted(unborn.items(), key=lambda kv: (kv[1][0], kv[0]))]
    ambiguous_list = [(c, n, why) for (c, n), why in sorted(ambiguous.items())]
    return NameTable(births, spellings, unborn_list, ambiguous_list)


def split_rows(rows, table):
    """-> (born, other): the indices (0-based into rows) of the rows whose names are all born and unambiguous, and [(index, refusal name, reason)] for the others."""
    born, other = [], []
    for i, r in enumerate(rows):
        try:
            for col, n in row_names(r):
                table.resolve(col, n)
            born.append(i)
        except LineFormRefused as e:
            other.append((i, e.name, e.reason))
    return born, other


# ---------------------------------------------------------------------------------------------------------------------------------- writing a row

def _scalar_piece(name, column, table):
    return table.id_of(table.names[table.resolve(column, name)])


def _field_piece(value, column, table):
    marks = MARKS_OF[column]
    if value is None:
        return EMPTY
    if isinstance(value, Not):
        if "n" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "the NOT mark is not allowed in %s" % column)
        inner = value.value
        if isinstance(inner, (Not, type(None))):
            raise LineFormRefused(BAD_NESTING, "NOT wraps a field value, not another NOT or an empty field")
        return NOT + _field_piece(inner, column, table)
    if isinstance(value, Detailed):
        if "d" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "the detail is not allowed in %s" % column)
        inner = value.value
        if isinstance(inner, (Not, Detailed, type(None))):
            raise LineFormRefused(BAD_NESTING, "a detail attaches straight after a field's value, never after a mark or an empty field")
        d = value.extra
        if not isinstance(d, str) or not d or any(c in DETAIL_FORBIDDEN for c in d):
            raise LineFormRefused(GLYPH_IN_DETAIL, "a detail is a non-empty text with no separator, underscore, exclamation or semicolon: %r" % (d,), [d])
        return _field_piece(inner, column, table) + DETAIL + d
    if isinstance(value, Kind):
        if "k" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "a kind mark is not allowed in %s" % column)
        if not isinstance(value.value, str):
            raise LineFormRefused(BAD_NESTING, "a kind mark joins to one id")
        return _scalar_piece(value.extra, column, table) + JOIN + _scalar_piece(value.value, column, table)
    if isinstance(value, (list, tuple)):
        if "l" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "a list is not allowed in %s" % column)
        if len(value) < 2:
            raise LineFormRefused(LIST_TOO_SHORT, "a list has two members or more (a list of one is the member alone): %r" % (list(value),))
        for m in value:
            if not isinstance(m, str):
                raise LineFormRefused(BAD_NESTING, "a list holds names only")
        return LISTMARK.join(_scalar_piece(m, column, table) for m in value)
    if isinstance(value, str):
        return _scalar_piece(value, column, table)
    raise LineFormRefused(NOT_A_ROW, "a field of %s is a name, a list or a marked field: %r" % (column, value))


_TIME_MARKS = {}      # the marks of each time text this load has encoded, keyed by the text; a refused text is never kept


def _time_piece(text):
    kept = _TIME_MARKS.get(text) if type(text) is str else None
    if kept is not None:
        return kept
    try:
        marks = time_codec.encode_iso(text)
    except time_codec.TimeCodecRefused as e:
        raise LineFormRefused("time-" + e.name, e.reason, [text])
    if any(c in GLYPHS + SEPARATORS for c in marks):
        raise LineFormRefused(GLYPH_IN_TIME, "a time piece holds a mark of the form: %r" % marks, [marks])
    if type(text) is str:
        _TIME_MARKS[text] = marks
    return marks


def _chain_pieces(chain):
    if not isinstance(chain, (list, tuple)) or len(chain) != 4 or not all(isinstance(c, str) and c and not any(s in c for s in SEPARATORS) for c in chain):
        raise LineFormRefused(BAD_CHAIN, "the four chain pieces are four non-empty texts with no separator: %r" % (chain,))
    return list(chain)


def encode_row(row, table, times, chain=None):
    """One row as one line (with its closing new line). times: the three old record time texts (record, submission, occurrence), written through the codec. chain: None for a row
    up to and including the sealing row, else the four pieces (previous hash, actor's, store's and system's signature) of a row after it. Refuses by name; never repairs."""
    if not isinstance(row, dict):
        raise LineFormRefused(NOT_A_ROW, "a row is a mapping")
    extra = sorted(k for k in row if k not in ROW_KEYS)
    if extra:
        raise LineFormRefused(UNKNOWN_FIELD, "fields this form has no piece for: %s" % ", ".join(extra), extra)
    unborn = []
    for col, n in row_names(row):
        try:
            table.resolve(col, n)
        except LineFormRefused as e:
            if e.name in (UNBORN_NAME, AMBIGUOUS_NAME):
                unborn.append("%s %s" % (col, n))
            else:
                raise
    if unborn:
        raise LineFormRefused(UNBORN_NAME, "names with no usable birth: %s" % "; ".join(unborn), unborn)
    for col in REQUIRED_COLUMNS:
        if row.get(col) is None:
            raise LineFormRefused(REQUIRED_EMPTY, "the %s of a row is never empty" % col)
    pieces = [_field_piece(row.get(col), col, table) for col in COLUMNS]
    if not isinstance(times, (list, tuple)) or len(times) != TIME_PIECES:
        raise LineFormRefused(BAD_TIME, "three times are given: record, submission, occurrence")
    pieces += [_time_piece(t) for t in times]
    if chain is not None:
        pieces += _chain_pieces(chain)
    payload_text = None
    if row.get("payload") is not None:
        p = row["payload"]
        if not isinstance(p, dict):
            raise LineFormRefused(PAYLOAD_NOT_OBJECT, "a payload is one JSON object: %r" % (p,))
        if not p:
            raise LineFormRefused(EMPTY_PAYLOAD, "an empty payload {} is refused as a form of no payload (a row with none ends after its last piece)")
        try:
            payload_text = json.dumps(p, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError) as e:
            raise LineFormRefused(PAYLOAD_NOT_OBJECT, "the payload is not JSON: %s" % e)
    return " ".join(pieces) + (TAB + payload_text if payload_text is not None else "") + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- reading a line

def _decode_scalar(piece, column, table):
    return table.spell(column, parse_id(piece))


def _field_value(piece, column, table):
    marks = MARKS_OF[column]
    if piece == EMPTY:
        return None
    if piece.startswith(NOT):
        if "n" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "the NOT mark is not allowed in %s" % column)
        rest = piece[len(NOT):]
        if not rest or rest == EMPTY or rest.startswith(NOT):
            raise LineFormRefused(BAD_NESTING, "NOT wraps a field value: %r" % piece)
        return Not(_field_value(rest, column, table))
    if DETAIL in piece:
        if "d" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "the detail is not allowed in %s" % column)
        value, detail = piece.split(DETAIL, 1)
        if not value or value == EMPTY or not detail or any(c in DETAIL_FORBIDDEN for c in detail):
            raise LineFormRefused(GLYPH_IN_DETAIL, "a detail follows a field's value and holds no separator, underscore, exclamation or semicolon: %r" % piece)
        return Detailed(_field_value(value, column, table), detail)
    if LISTMARK in piece:
        if "l" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "a list is not allowed in %s" % column)
        members = piece.split(LISTMARK)
        if any(not m for m in members):
            raise LineFormRefused(EMPTY_LIST_MEMBER, "a list has no empty member: %r" % piece)
        if len(members) < 2:
            raise LineFormRefused(LIST_TOO_SHORT, "a list has two members or more: %r" % piece)
        return [_decode_scalar(m, column, table) for m in members]
    if JOIN in piece:
        if "k" not in marks:
            raise LineFormRefused(MARK_NOT_ALLOWED, "a kind mark is not allowed in %s" % column)
        kind, ident = piece.split(JOIN, 1)
        return Kind(_decode_scalar(kind, column, table), _decode_scalar(ident, column, table))
    return _decode_scalar(piece, column, table)


_TIME_TEXTS = {}      # the time text of each piece this load has decoded, keyed by the piece's text; a refused piece is never kept


def _time_text(piece):
    kept = _TIME_TEXTS.get(piece)
    if kept is not None:
        return kept
    if any(c in GLYPHS + SEPARATORS for c in piece):
        raise LineFormRefused(GLYPH_IN_TIME, "a time piece holds a mark of the form: %r" % piece, [piece])
    try:
        text = time_codec.decode_iso(piece)
    except time_codec.TimeCodecRefused as e:
        raise LineFormRefused("time-" + e.name, e.reason, [piece])
    _TIME_TEXTS[piece] = text
    return text


def decode_line(line, table, sealed=False):
    """-> (row, times, chain). sealed=False reads the 8 pieces of a row up to and including the sealing row, sealed=True the 12 of a row after it; any other count is refused by name.
    The row holds the five columns (a column that is empty is left out) and a payload only when the line has a tab. Refuses by name; never repairs."""
    if not isinstance(line, str):
        raise LineFormRefused(NOT_A_TEXT, "a line is a text")
    text = line[:-1] if line.endswith("\n") else line
    if "\n" in text or "\r" in text:
        raise LineFormRefused(MORE_THAN_ONE_LINE, "a line holds no new line or carriage return before its end")
    head, tab, payload_text = text.partition(TAB)
    if tab and payload_text == "":
        raise LineFormRefused(PAYLOAD_MISSING, "a tab is written only when a payload follows it")
    pieces = head.split(" ")
    if any(p == "" for p in pieces):
        raise LineFormRefused(EMPTY_PIECE, "a piece is never empty (the empty mark is the underscore); the line has %d pieces counted by the space" % len(pieces))
    want = PIECES_SEALED if sealed else PIECES_PLAIN
    if len(pieces) != want:
        raise LineFormRefused(WRONG_PIECE_COUNT, "%d pieces, not %d (a line %s the sealing row)" % (len(pieces), want, "after" if sealed else "up to and including"), [str(len(pieces))])
    row = {}
    for col, piece in zip(COLUMNS, pieces):
        v = _field_value(piece, col, table)
        if v is None:
            if col in REQUIRED_COLUMNS:
                raise LineFormRefused(REQUIRED_EMPTY, "the %s of a row is never empty" % col)
            continue
        row[col] = v
    times = tuple(_time_text(p) for p in pieces[len(COLUMNS):len(COLUMNS) + TIME_PIECES])
    chain = tuple(pieces[PIECES_PLAIN:]) if sealed else None
    if tab:
        def _refuse_constant(c):
            raise ValueError(c)
        try:
            obj = json.loads(payload_text, parse_constant=_refuse_constant)
        except ValueError:
            raise LineFormRefused(PAYLOAD_NOT_OBJECT, "the text after the tab does not read as one JSON object")
        if not isinstance(obj, dict):
            raise LineFormRefused(PAYLOAD_NOT_OBJECT, "the text after the tab is not a JSON object")
        if not obj:
            raise LineFormRefused(EMPTY_PAYLOAD, "an empty payload {} is refused as a form of no payload")
        if json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False) != payload_text:
            raise LineFormRefused(PAYLOAD_NOT_COMPACT, "the payload is not written as one object with no spaces outside quoted text")
        row["payload"] = obj
    return row, times, chain


# ---------------------------------------------------------------------------------------------------------------------------------- the size, information only

def size_report(rows, lines):
    """The bytes of the lines against the bytes of the same rows as the pack's JSON, and the share the z. prefix takes. Information only; nothing is decided from it.
    lines: the written lines (each with its closing new line), 8 pieces each, the same rows in the same order."""
    time_bytes = 3 * (1 + time_codec.LEFT_WIDTH + time_codec.RIGHT_WIDTH)
    total = head = payload = ids = 0
    for ln in lines:
        b = ln.encode("utf-8")
        h, tab, p = ln.rstrip("\n").partition(TAB)
        total += len(b)
        head += len(h.encode("utf-8"))
        payload += len(tab.encode("utf-8")) + len(p.encode("utf-8"))      # the tab and the payload text; the closing new line is one byte a row, counted in the total only
        ids += len(re.findall(ID_MASK_PATTERN, h))
    compact = sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in rows)
    indented = sum(len(json.dumps(r, indent=2, ensure_ascii=False).encode("utf-8")) for r in rows)
    n = len(lines)
    without_times = total - n * time_bytes
    return {
        "rows": n, "lines_bytes": total, "time_bytes": n * time_bytes, "lines_bytes_without_times": without_times, "pieces_bytes": head, "payload_bytes": payload,
        "id_pieces": ids, "z_prefix_bytes": ids * len(ID_FAMILY),
        "json_compact_bytes": compact, "json_indent2_bytes": indented,
    }
