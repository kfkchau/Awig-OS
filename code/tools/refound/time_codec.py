#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a small pure tool that writes a moment as a fixed-width run of base62
# marks, the whole minutes since the start of year 0 and the nanoseconds into that minute, reads it back, and gives back the old record's time text exactly; it opens no file of the
# record and runs over no row). NON-GOAL: no offensive capability. Validate by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""time_codec.py - THE TIME CODEC (AWIG-REFOUND-TM1): a time in the owner's two base62 parts, and the old record's time text given back exactly.

    python3 tools/refound/time_codec.py encode 2026-09-07T03:17:55.005546+00:00     ->  the 13 marks (a minus sign in front before the split)
    python3 tools/refound/time_codec.py decode 187SE40000000                        ->  1970-01-01T00:00:00+00:00
  exit 0 written; exit 2 refused (the refusal's name and reason on stderr, nothing on stdout). The tool opens no file and runs over no row.

THE FORM. A time is a count of nanoseconds since 0000-01-01T00:00:00Z on the proleptic Gregorian calendar (year 0 a leap year; a minute is exactly 60 seconds, no leap second).
That count is cut by FLOOR division into two parts and each part is written in base62 with a fixed width:
    LEFT    the whole minutes since the start of year 0, 6 marks; a minus sign in front when the moment is before the start of year 0 (the minutes are then negative)
    RIGHT   the nanoseconds into that minute, 0 to 59,999,999,999, 7 marks
  The alphabet is the digits, then A to Z, then a to z, in ASCII order, so that texts of equal width sort in time order for every time from the start of year 0 on. (This order is
  the builder's proposal in the plan, not yet ruled by the owner; it is ONE constant.) 62 to the 6th is 56,800,235,584 and a minute is 60,000,000,000 nanoseconds, so the left needs 6
  marks only up to 56,800,235,583 minutes and the right needs 7. The day count is integer arithmetic: Python's datetime cannot hold year 0.

THE OLD TEXT BACK (the +00:00 family, the shapes the record's own writer prints: isoformat's rule). decode_iso prints a six-digit fraction when the microsecond is not 0 and NO
  fraction when it is, ending +00:00, so both spellings come back from the value alone. encode_iso accepts exactly those two shapes and REFUSES BY NAME: the no-fraction Z shape, the
  six-digit Z shape, a six-digit text whose fraction is 000000 (isoformat never writes it), any other shape, a second of 60, a year before 1 and a left part over 6 marks. It never
  guesses a shape. decode refuses by name a text of 12 or 14 marks, a mark outside the alphabet, a right part above 59,999,999,999, and (decode_iso) a right part that is not a whole
  number of microseconds (the old text holds no nanosecond), and a year outside 1 to 9999 (the old text holds four digits of year). The integer functions keep the nanosecond.
"""
import re
import sys

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BASE = 62
LEFT_WIDTH = 6
RIGHT_WIDTH = 7
NS_PER_SECOND = 1000000000
NS_PER_MINUTE = 60000000000
NS_PER_DAY = 86400000000000
MAX_RIGHT = 59999999999
MAX_LEFT = BASE ** LEFT_WIDTH - 1
DAYS_PER_400_YEARS = 146097

# the names of the refusals (the exact words a caller or a test reads from TimeCodecRefused.name)
NO_FRACTION_Z = "no-fraction-Z-shape"
SIX_DIGIT_Z = "six-digit-Z-shape"
ZERO_FRACTION = "six-digit-fraction-000000"
OTHER_SHAPE = "other-shape"
SECOND_60 = "second-60"
YEAR_BEFORE_1 = "year-before-1"
YEAR_AFTER_9999 = "year-after-9999"
OUT_OF_RANGE = "date-or-time-out-of-range"
LEFT_OVER_6 = "left-part-over-6-marks"
WRONG_WIDTH = "wrong-width"
OUTSIDE_MARK = "mark-outside-alphabet"
RIGHT_OVER_MAX = "right-part-over-59999999999"
NOT_WHOLE_MICROSECONDS = "right-part-not-whole-microseconds"
MINUS_ON_ZERO_LEFT = "minus-sign-before-a-zero-left-part"
NOT_AN_INTEGER = "not-an-integer"
NOT_A_TEXT = "not-a-text"


class TimeCodecRefused(ValueError):
    """A refusal; .name is one of the names above, never a guess."""

    def __init__(self, name, reason):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason


_INDEX = dict((c, i) for i, c in enumerate(ALPHABET))

# the shapes the record's own writer prints (isoformat, a UTC moment): four-digit year, fraction of six digits or none, +00:00
_PLUS = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]{6}))?\+00:00")
_Z_NO_FRACTION = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
_Z_SIX_DIGITS = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6}Z")

_CUM_DAYS = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)     # days before each month in a common year
_MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def is_leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def _leaps_before(y):
    """How many leap years lie in [0, y): the count of multiples of 4, less the multiples of 100, plus the multiples of 400 (ceiling division, right for every integer y)."""
    return (y + 3) // 4 - (y + 99) // 100 + (y + 399) // 400


def _days_before_year(y):
    return 365 * y + _leaps_before(y)


def _month_length(y, m):
    return 29 if (m == 2 and is_leap(y)) else _MONTH_DAYS[m - 1]


def _check_int(v, what):
    if isinstance(v, bool) or not isinstance(v, int):
        raise TimeCodecRefused(NOT_AN_INTEGER, "%s is not an integer: %r" % (what, v))


def to_ns(year, month, day, hour=0, minute=0, second=0, nanosecond=0):
    """The integer count of nanoseconds since 0000-01-01T00:00:00Z of a calendar moment. A second of 60 is refused (the policy), so is any part out of its range."""
    for v, what in ((year, "year"), (month, "month"), (day, "day"), (hour, "hour"), (minute, "minute"), (second, "second"), (nanosecond, "nanosecond")):
        _check_int(v, what)
    if second == 60:
        raise TimeCodecRefused(SECOND_60, "a second of 60 is refused (no leap second)")
    if not (1 <= month <= 12 and 1 <= day <= _month_length(year, month) and 0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59 and 0 <= nanosecond <= 999999999):
        raise TimeCodecRefused(OUT_OF_RANGE, "no such moment: %r" % ((year, month, day, hour, minute, second, nanosecond),))
    days = _days_before_year(year) + _CUM_DAYS[month - 1] + (1 if (month > 2 and is_leap(year)) else 0) + day - 1
    return (((days * 24 + hour) * 60 + minute) * 60 + second) * NS_PER_SECOND + nanosecond


def from_ns(ns):
    """The calendar moment of a count: (year, month, day, hour, minute, second, nanosecond). Year may be 0 or negative."""
    _check_int(ns, "the count")
    days, rest = divmod(ns, NS_PER_DAY)
    y = (days * 400) // DAYS_PER_400_YEARS
    while _days_before_year(y + 1) <= days:
        y += 1
    while _days_before_year(y) > days:
        y -= 1
    doy = days - _days_before_year(y)
    m = 1
    while doy >= _month_length(y, m):
        doy -= _month_length(y, m)
        m += 1
    seconds, nanos = divmod(rest, NS_PER_SECOND)
    minutes, sec = divmod(seconds, 60)
    hour, minute = divmod(minutes, 60)
    return (y, m, doy + 1, hour, minute, sec, nanos)


def _write62(n, width):
    if n < 0:
        raise TimeCodecRefused(OUTSIDE_MARK, "a part below zero cannot be written: %d" % n)
    out = []
    for _ in range(width):
        n, r = divmod(n, BASE)
        out.append(ALPHABET[r])
    if n:
        raise TimeCodecRefused(LEFT_OVER_6 if width == LEFT_WIDTH else RIGHT_OVER_MAX, "the part does not fit %d marks" % width)
    return "".join(reversed(out))


def _read62(marks):
    n = 0
    for c in marks:
        n = n * BASE + _INDEX[c]
    return n


def encode_ns(ns):
    """The 13 marks of a count (a minus sign in front when the moment is before the start of year 0)."""
    _check_int(ns, "the count")
    left, right = divmod(ns, NS_PER_MINUTE)
    if abs(left) > MAX_LEFT:
        raise TimeCodecRefused(LEFT_OVER_6, "the left part %d is over 6 marks (above %d minutes either side of the start of year 0)" % (left, MAX_LEFT))
    return ("-" if left < 0 else "") + _write62(abs(left), LEFT_WIDTH) + _write62(right, RIGHT_WIDTH)


def decode_ns(text):
    """The count of 13 marks (with an optional single minus sign in front); refuses by name any text that is not exactly that."""
    if not isinstance(text, str):
        raise TimeCodecRefused(NOT_A_TEXT, "not a text: %r" % (text,))
    negative = text.startswith("-")
    marks = text[1:] if negative else text
    if len(marks) != LEFT_WIDTH + RIGHT_WIDTH:
        raise TimeCodecRefused(WRONG_WIDTH, "%d marks, not %d" % (len(marks), LEFT_WIDTH + RIGHT_WIDTH))
    for c in marks:
        if c not in _INDEX:
            raise TimeCodecRefused(OUTSIDE_MARK, "%r is not a mark of the alphabet" % c)
    left = _read62(marks[:LEFT_WIDTH])
    right = _read62(marks[LEFT_WIDTH:])
    if right > MAX_RIGHT:
        raise TimeCodecRefused(RIGHT_OVER_MAX, "the right part %d is above %d" % (right, MAX_RIGHT))
    if negative and left == 0:
        raise TimeCodecRefused(MINUS_ON_ZERO_LEFT, "a minus sign before a left part of zero has no value of its own")
    return (-left if negative else left) * NS_PER_MINUTE + right


def encode_iso(text):
    """The 13 marks of an old record time text. Accepts the two +00:00 shapes isoformat writes; every other shape is refused by name."""
    if not isinstance(text, str):
        raise TimeCodecRefused(NOT_A_TEXT, "not a text: %r" % (text,))
    if _Z_NO_FRACTION.fullmatch(text):
        raise TimeCodecRefused(NO_FRACTION_Z, "the no-fraction Z shape is not the +00:00 family and is not given back: %r" % text)
    if _Z_SIX_DIGITS.fullmatch(text):
        raise TimeCodecRefused(SIX_DIGIT_Z, "the six-digit Z shape is not the +00:00 family and is not given back: %r" % text)
    mo = _PLUS.fullmatch(text)
    if mo is None:
        raise TimeCodecRefused(OTHER_SHAPE, "not a shape the codec gives back: %r" % text)
    y, mth, d, h, mi, s = [int(g) for g in mo.groups()[:6]]
    frac = mo.group(7)
    if frac == "000000":
        raise TimeCodecRefused(ZERO_FRACTION, "a six-digit fraction of 000000 is never written by isoformat: %r" % text)
    if y < 1:
        raise TimeCodecRefused(YEAR_BEFORE_1, "a year before 1 is refused: %r" % text)
    nanos = int(frac) * 1000 if frac is not None else 0
    return encode_ns(to_ns(y, mth, d, h, mi, s, nanos))


def decode_iso(text):
    """The old record time text of 13 marks, by isoformat's rule: a six-digit fraction when the microsecond is not 0, none when it is, ending +00:00."""
    ns = decode_ns(text)
    y, mth, d, h, mi, s, nanos = from_ns(ns)
    if y < 1:
        raise TimeCodecRefused(YEAR_BEFORE_1, "year %d cannot be written as an old text" % y)
    if y > 9999:
        raise TimeCodecRefused(YEAR_AFTER_9999, "year %d cannot be written as an old text of four digits of year" % y)
    if nanos % 1000:
        raise TimeCodecRefused(NOT_WHOLE_MICROSECONDS, "the right part holds %d nanoseconds past the second, not a whole number of microseconds" % nanos)
    micro = nanos // 1000
    return "%04d-%02d-%02dT%02d:%02d:%02d%s+00:00" % (y, mth, d, h, mi, s, (".%06d" % micro) if micro else "")


def main(argv):
    if len(argv) != 3 or argv[1] not in ("encode", "decode"):
        sys.stderr.write("usage: time_codec.py encode ISO_TEXT | decode MARKS\n")
        return 2
    try:
        out = encode_iso(argv[2]) if argv[1] == "encode" else decode_iso(argv[2])
    except TimeCodecRefused as e:
        sys.stderr.write(str(e) + "\n")
        return 2
    sys.stdout.write(out + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
