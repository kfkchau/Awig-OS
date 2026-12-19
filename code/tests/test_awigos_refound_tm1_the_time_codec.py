# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a small pure tool that writes a moment as a fixed-width run of base62 marks,
# the whole minutes since the start of year 0 and the nanoseconds into that minute, reads it back, and gives back the old record's time text exactly). HOST ONLY: crafted times only, no
# file of the record is read, no row is translated, no world, no guest, no boot, no lock. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-TM1 - THE TIME CODEC WRITES AND READS A TIME IN THE OWNER'S TWO BASE62 PARTS AND GIVES BACK THE OLD TEXT EXACTLY: tools/refound/time_codec.py
(the plan's file name is in the unit's folder under the exec plans; plan sha256 d0105a41c08e4903a1d8fa9a7fb688e55d58b1163a697fe964f5f7178d302e93. The binding read for
tests/suite_classes.py is the tool's path: tools/refound/time_codec.py.)

HOST ONLY. Every time here is CRAFTED: written by this module (a seeded spread, listed special days, integers), never taken from a row of the record. The independent oracle
(an alphabet from the standard library's string module, a base62 routine and a day count by the standard library's date ordinals) shares no line with the tool. Every expected
value is written by hand from the plan or taken once by command and typed here (rule 16).

  T0  static: the tool carries the provenance header, none of the working words the rename gate searches and no path of the planning folder; it imports only re and sys; it opens no file.
  A2 (i)   WIDTH        every non-negative encode is exactly 13 marks of the alphabet.
  A2 (ii)  ROUND TRIP   a seeded spread of 10,000 crafted times (isoformat's own writing, a microsecond of 0 printed with no fraction) with the listed special days, every leap day of
                        years 1 to 9999, every minute boundary of a three-day span: the encode equals the oracle's text and decode gives back the exact text.
  A2 (iii) KNOWN VALUES year 0 start, 1970-01-01 (187SE4 then 0000000, the plan's hand value, and an independent routine agrees) and 2026-10-25T08:35:12.123456.
  A2 (iv)  ORDER        sorting the encoded texts of the crafted non-negative times equals sorting the times.
  A2 (v)   BEFORE THE SPLIT  minus one nanosecond; floor, not truncation; year 0 through the integer functions; encode_iso and decode_iso refuse a year before 1.
  A2 (vi)  REFUSALS BY NAME.
  A2 (vii) PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed
           (the unit's evidence folder, A2-plants-first-run.txt): 1 truncation for floor division, 2 the alphabet lower-upper-digits, 3 a right part of 6 marks, 4 1900 a leap year,
           5 the fraction always printed.
"""
import ast
import calendar
import datetime
import importlib.util
import os
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "time_codec.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    try:
        spec.loader.exec_module(m)
    finally:
        sys.modules.pop(name, None)
    return m


def read(path):
    with open(path, "rb") as f:
        return f.read()


# ---- typed by hand (the plan's hand values, or taken once by command from the independent routine below and typed) -----------------------------------------------------------------
PLAN_1970_LEFT = "187SE4"                    # the plan's hand value: 719,528 days x 1,440 = 1,036,120,320 minutes
PLAN_1970_RIGHT = "0000000"
MINUTES_1970 = 1036120320
DAYS_0000_TO_1970 = 719528
T_2026 = "2026-10-25T08:35:12.123456+00:00"
T_2026_LEFT = "1A8pt5"                        # 1,066,002,275 minutes
T_2026_RIGHT = "0DESmiu"                      # 12,123,456,000 nanoseconds into the minute
MINUS_ONE_LEFT = "-000001"                    # one minute before the split, the minus sign in front
MINUS_ONE_RIGHT = "13UXstT"                   # 59,999,999,999 in base62 (7 marks)
MAX_6_MARKS = "zzzzzz"                        # 62**6 - 1
NS_PER_MINUTE = 60000000000

# ---- the independent oracle -------------------------------------------------------------------------------------------------------------------------------------------------------
ORACLE_ALPHABET = string.digits + string.ascii_uppercase + string.ascii_lowercase


def o_b62(n, width):
    out = ""
    for _ in range(width):
        n, r = divmod(n, 62)
        out = ORACLE_ALPHABET[r] + out
    assert n == 0, "oracle: does not fit"
    return out


def o_ns(dt):
    """Nanoseconds since 0000-01-01T00:00:00 of a naive datetime: date ordinals count 0001-01-01 as 1, year 0 adds 366 days."""
    days = dt.toordinal() - 1 + 366
    return (((days * 24 + dt.hour) * 60 + dt.minute) * 60 + dt.second) * 10 ** 9 + dt.microsecond * 1000


def o_text(dt):
    ns = o_ns(dt)
    return o_b62(ns // NS_PER_MINUTE, 6) + o_b62(ns % NS_PER_MINUTE, 7)


def iso(dt):
    return dt.replace(tzinfo=datetime.timezone.utc).isoformat()


def is_leap_oracle(y):
    return calendar.isleap(y)


# ---- the crafted times -----------------------------------------------------------------------------------------------------------------------------------------------------------
_START = datetime.datetime(1, 1, 1)
_SECONDS = int((datetime.datetime(9999, 12, 31, 23, 59, 59) - _START).total_seconds())


_CRAFTED = []


def crafted():
    """Every crafted time as a naive datetime (a distinct set, in a fixed order; built once)."""
    if _CRAFTED:
        return _CRAFTED
    rng = random.Random(20261025)
    seen = {}

    def add(dt):
        seen.setdefault(dt, None)

    for i in range(10000):
        micro = 0 if i % 7 == 0 else rng.randrange(1, 1000000)
        add(_START + datetime.timedelta(seconds=rng.randrange(_SECONDS + 1), microseconds=micro))
    add(datetime.datetime(1, 1, 1))
    add(datetime.datetime(1970, 1, 1))
    add(datetime.datetime(2026, 10, 25, 8, 35, 12, 123456))
    add(datetime.datetime(2038, 1, 19, 3, 14, 7))
    add(datetime.datetime(9999, 12, 31, 23, 59, 59, 999999))
    for y in (1900, 2000, 2100):
        for d in range(-3, 4):
            base = datetime.datetime(y, 3, 1) + datetime.timedelta(days=d)
            add(base)
            add(base + datetime.timedelta(hours=23, minutes=59, seconds=59, microseconds=999999))
        add(datetime.datetime(y, 1, 1))
        add(datetime.datetime(y, 12, 31, 23, 59, 59, 999999))
    for y in range(1, 10000):
        if is_leap_oracle(y):
            add(datetime.datetime(y, 2, 29, 12, 34, 56, 789012))
    day = datetime.datetime(2026, 10, 24)
    for k in range(3 * 24 * 60):                # every minute boundary of a three-day span: the first instant of the minute and the last microsecond of the minute before
        edge = day + datetime.timedelta(minutes=k)
        add(edge)
        add(edge - datetime.timedelta(microseconds=1))
    _CRAFTED.extend(seen)
    return _CRAFTED


# ---- the checks, each a function of a loaded module so that a plant is judged by the same check as the real tool -------------------------------------------------------------------
def check_width(m):
    for ns in (0, 1, NS_PER_MINUTE - 1, NS_PER_MINUTE, MINUTES_1970 * NS_PER_MINUTE, 62 ** 6 * NS_PER_MINUTE - 1, 59999999999, 3 * 10 ** 12):
        t = m.encode_ns(ns)
        assert len(t) == 13 and all(c in ORACLE_ALPHABET for c in t), (ns, t)
    for dt in crafted()[:3000]:
        t = m.encode_iso(iso(dt))
        assert len(t) == 13 and all(c in ORACLE_ALPHABET for c in t), (dt, t)


def check_roundtrip(m):
    for dt in crafted():
        text = iso(dt)
        enc = m.encode_iso(text)
        assert enc == o_text(dt), ("encode differs from the oracle", text, enc, o_text(dt))
        back = m.decode_iso(enc)
        assert back == text, ("round trip", text, enc, back)
        assert ("." in text) == (dt.microsecond != 0)         # the oracle's own claim about isoformat: no fraction at a microsecond of 0
        assert ("." in back) == (dt.microsecond != 0)


def check_known(m):
    assert m.to_ns(0, 1, 1) == 0 and m.encode_ns(0) == "0000000" + "000000"
    assert o_b62(MINUTES_1970, 6) == PLAN_1970_LEFT                      # the independent routine against the plan's hand value
    assert m.encode_iso("1970-01-01T00:00:00+00:00") == PLAN_1970_LEFT + PLAN_1970_RIGHT
    assert m.decode_iso(PLAN_1970_LEFT + PLAN_1970_RIGHT) == "1970-01-01T00:00:00+00:00"
    assert m.encode_iso(T_2026) == T_2026_LEFT + T_2026_RIGHT
    assert m.decode_iso(T_2026_LEFT + T_2026_RIGHT) == T_2026
    assert m.to_ns(1970, 1, 1) == DAYS_0000_TO_1970 * 86400 * 10 ** 9


def check_order(m):
    times = sorted(crafted())
    by_text = sorted(times, key=lambda dt: m.encode_iso(iso(dt)))
    assert by_text == times, "the sort of the encoded texts is not the sort of the times"


def check_before_split(m):
    assert m.encode_ns(-1) == MINUS_ONE_LEFT + MINUS_ONE_RIGHT, m.encode_ns(-1)
    assert m.decode_ns(MINUS_ONE_LEFT + MINUS_ONE_RIGHT) == -1
    assert m.from_ns(-1) == (-1, 12, 31, 23, 59, 59, 999999999)
    assert m.encode_ns(-NS_PER_MINUTE) == "-000001" + "0000000" and m.encode_ns(-NS_PER_MINUTE - 1) == "-000002" + MINUS_ONE_RIGHT
    rng = random.Random(7)
    for _ in range(2000):
        ns = -rng.randrange(1, (62 ** 6 - 1) * NS_PER_MINUTE)
        assert m.decode_ns(m.encode_ns(ns)) == ns, ns
        assert m.to_ns(*m.from_ns(ns)) == ns, ns
    for ns in range(-3, 4):
        assert m.decode_ns(m.encode_ns(ns)) == ns and m.to_ns(*m.from_ns(ns)) == ns
    # year 0 through the integer functions only
    assert m.from_ns(0) == (0, 1, 1, 0, 0, 0, 0) and m.to_ns(0, 2, 29, 12, 0, 0, 5) == m.to_ns(0, 1, 1) + (31 + 28) * 86400 * 10 ** 9 + 12 * 3600 * 10 ** 9 + 5
    assert m.from_ns(m.to_ns(0, 12, 31, 23, 59, 59, 999999999)) == (0, 12, 31, 23, 59, 59, 999999999)
    assert m.from_ns(m.to_ns(0, 12, 31) + 86400 * 10 ** 9) == (1, 1, 1, 0, 0, 0, 0)       # year 0 has 366 days
    for text, name in (("0000-01-01T00:00:00+00:00", "year-before-1"),):
        try:
            m.encode_iso(text)
        except m.TimeCodecRefused as e:
            assert e.name == name, e.name
        else:
            raise AssertionError("encode_iso took a year before 1")
    try:
        m.decode_iso(m.encode_ns(-1))
    except m.TimeCodecRefused as e:
        assert e.name == "year-before-1", e.name
    else:
        raise AssertionError("decode_iso printed a year before 1")


def _refused(m, fn, arg, name):
    try:
        fn(arg)
    except m.TimeCodecRefused as e:
        assert e.name == name, ("refused under the wrong name", arg, e.name, name)
        assert name in str(e), str(e)
        return
    raise AssertionError("not refused: %r" % (arg,))


def check_refusals(m):
    enc = m.encode_iso
    _refused(m, enc, "2026-10-01T00:00:00Z", "no-fraction-Z-shape")
    _refused(m, enc, "2026-10-01T19:17:23.803000Z", "six-digit-Z-shape")
    _refused(m, enc, "2026-10-01T19:17:23.000000+00:00", "six-digit-fraction-000000")
    for other in ("2026-10-01T19:17:23.5+00:00", "2026-10-01 19:17:23+00:00", "2026-10-01T19:17:23+01:00", "2026-10-01T19:17:23.803000", "2026-10-01", "", "x",
                  "2026-10-01T19:17:23.803000000+00:00", "2026-10-01T19:17:23.803000+00:00 ", "2026-10-01T19:17:23.803000+00:00\n", "٢026-10-01T19:17:23+00:00",
                  "2026-10-01T19:17:23z", "+2026-10-01T19:17:23+00:00", "12026-10-01T19:17:23+00:00"):
        _refused(m, enc, other, "other-shape")
    _refused(m, enc, "2026-10-01T19:17:60+00:00", "second-60")
    _refused(m, enc, "2026-10-01T19:17:60.500000+00:00", "second-60")
    _refused(m, enc, "0000-01-01T00:00:00+00:00", "year-before-1")
    _refused(m, enc, "0000-12-31T23:59:59.999999+00:00", "year-before-1")
    for bad in ("2026-13-01T00:00:00+00:00", "2026-02-30T00:00:00+00:00", "1900-02-29T00:00:00+00:00", "2026-10-01T24:00:00+00:00", "2026-10-01T19:60:00+00:00", "2026-00-10T00:00:00+00:00",
                "2026-10-00T00:00:00+00:00", "2026-10-01T19:17:61+00:00"):
        _refused(m, enc, bad, "date-or-time-out-of-range")
    _refused(m, enc, 5, "not-a-text")
    _refused(m, enc, None, "not-a-text")
    # a left part over 6 marks: the integers (a four-digit year never reaches it)
    _refused(m, m.encode_ns, 62 ** 6 * NS_PER_MINUTE, "left-part-over-6-marks")
    _refused(m, m.encode_ns, -(62 ** 6) * NS_PER_MINUTE, "left-part-over-6-marks")
    assert m.encode_ns(62 ** 6 * NS_PER_MINUTE - 1) == MAX_6_MARKS + MINUS_ONE_RIGHT        # the last count a 6-mark left part holds
    assert m.decode_ns(MAX_6_MARKS + MINUS_ONE_RIGHT) == 62 ** 6 * NS_PER_MINUTE - 1
    _refused(m, m.encode_ns, "5", "not-an-integer")
    _refused(m, m.encode_ns, 5.0, "not-an-integer")
    _refused(m, m.encode_ns, True, "not-an-integer")
    # to_ns
    _refused(m, lambda a: m.to_ns(*a), (2026, 10, 1, 19, 17, 60), "second-60")
    _refused(m, lambda a: m.to_ns(*a), (2026, 10, 1, 19, 17, 59, 1000000000), "date-or-time-out-of-range")
    # decode
    dec = m.decode_iso
    for t in ("187SE400000", "187SE4000000", "187SE40000000".replace("0000000", "00000000"), "-187SE400000", "", "-", "187SE4"):
        _refused(m, dec, t, "wrong-width")
        _refused(m, m.decode_ns, t, "wrong-width")
    for t in ("187SE4000000!", "187SE4 000000", "187SE4000000é", "-187SE4000000!", "--187SE4000000", "187SE4+000000", "187SE4\n000000"):
        _refused(m, dec, t, "mark-outside-alphabet")
    right_over = "187SE4" + o_b62(59999999999 + 1, 7)                                        # 60,000,000,000: one past the last nanosecond of a minute
    _refused(m, dec, right_over, "right-part-over-59999999999")
    _refused(m, dec, "187SE4" + "zzzzzzz", "right-part-over-59999999999")
    assert m.decode_ns("187SE4" + o_b62(59999999999, 7)) == MINUTES_1970 * NS_PER_MINUTE + 59999999999     # the last right part is accepted
    _refused(m, dec, "187SE4" + o_b62(1, 7), "right-part-not-whole-microseconds")            # one nanosecond
    _refused(m, dec, "187SE4" + o_b62(1500, 7), "right-part-not-whole-microseconds")
    assert m.decode_iso("187SE4" + o_b62(1000, 7)) == "1970-01-01T00:00:00.000001+00:00"      # one microsecond is whole
    _refused(m, m.decode_ns, "-000000" + "0000000", "minus-sign-before-a-zero-left-part")
    _refused(m, m.decode_ns, "-000000" + o_b62(5, 7), "minus-sign-before-a-zero-left-part")
    _refused(m, m.decode_ns, 5, "not-a-text")
    _refused(m, dec, "zzzzzz" + "0000000", "year-after-9999")
    # an arrival within the four-digit years keeps its shape
    assert dec(enc("9999-12-31T23:59:59.999999+00:00")) == "9999-12-31T23:59:59.999999+00:00"
    assert dec(enc("0001-01-01T00:00:00+00:00")) == "0001-01-01T00:00:00+00:00"


CHECKS = (("width", check_width), ("roundtrip", check_roundtrip), ("known", check_known), ("order", check_order), ("before_split", check_before_split), ("refusals", check_refusals))

PLANT_TERMS = {
    1: ("    left, right = divmod(ns, NS_PER_MINUTE)\n",
        "    left = abs(ns) // NS_PER_MINUTE * (1 if ns >= 0 else -1); right = ns - left * NS_PER_MINUTE\n"),
    2: ('ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"', 'ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"'),
    3: ("RIGHT_WIDTH = 7\n", "RIGHT_WIDTH = 6\n"),
    4: ("(y % 100 != 0 or y % 400 == 0)", "True"),
    5: ('(".%06d" % micro) if micro else ""', '(".%06d" % micro) if True else ""'),
}
PLANT_REDS = {1: "before_split", 2: "order", 3: "width", 4: "roundtrip", 5: "roundtrip"}
PLANT_NAMES = {1: "truncation in place of floor division", 2: "the alphabet in the order lower, upper, digits", 3: "a right part of 6 marks", 4: "1900 taken as a leap year",
               5: "the fraction always printed"}


def run_check(fn, m):
    """-> None when the check holds, else the first failure as text (an assertion or any error the plant provokes)."""
    try:
        fn(m)
    except BaseException as e:      # a plant may break the tool in any way; the check must still say red
        return "%s: %s" % (type(e).__name__, str(e)[:120])
    return None


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-tm1-test-")
    try:
        path = os.path.join(d, "time_codec_plant%d.py" % n)
        with open(path, "w", encoding="utf-8") as f:
            f.write(src.replace(old, new))
        return load(path, "time_codec_plant%d" % n)
    finally:
        shutil.rmtree(d, ignore_errors=True)


REAL = load(TOOL, "time_codec_real_tm1")


class TestT0Static(unittest.TestCase):
    def test_the_tool_carries_the_header_and_no_working_word_and_no_planning_path(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", src, re.I))
        self.assertNotIn("planning/", src)
        tst = read(os.path.join(HERE, os.path.basename(__file__))).decode("utf-8")
        self.assertIsNone(re.search(r"gov[-_]?os", tst, re.I))

    def test_the_tool_imports_only_re_and_sys_and_opens_no_file(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        mods = set()
        calls = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add((node.module or "").split(".")[0])
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.add(node.func.id)
        self.assertEqual(mods, {"re", "sys"})
        self.assertFalse(calls & {"open", "exec", "eval", "compile", "__import__"}, calls)

    def test_each_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for n, (old, _new) in PLANT_TERMS.items():
            self.assertEqual(src.count(old), 1, "plant %d term %r" % (n, old))

    def test_the_constants_are_the_ruled_widths(self):
        self.assertEqual((REAL.LEFT_WIDTH, REAL.RIGHT_WIDTH, REAL.BASE), (6, 7, 62))
        self.assertEqual(REAL.ALPHABET, ORACLE_ALPHABET)
        self.assertEqual(len(set(REAL.ALPHABET)), 62)
        self.assertEqual(REAL.NS_PER_MINUTE, NS_PER_MINUTE)
        self.assertEqual(REAL.MAX_LEFT, 62 ** 6 - 1)
        self.assertLess(REAL.MAX_RIGHT, 62 ** 7)
        self.assertGreater(REAL.MAX_RIGHT + 1, 62 ** 6)


class TestTheCrafted(unittest.TestCase):
    def test_the_crafted_set_holds_what_the_plan_lists(self):
        c = crafted()
        self.assertEqual(len(c), len(set(c)))
        for dt in (datetime.datetime(1, 1, 1), datetime.datetime(1970, 1, 1), datetime.datetime(2026, 10, 25, 8, 35, 12, 123456), datetime.datetime(2038, 1, 19, 3, 14, 7),
                   datetime.datetime(9999, 12, 31, 23, 59, 59, 999999), datetime.datetime(1900, 3, 1), datetime.datetime(2000, 2, 29, 12, 34, 56, 789012),
                   datetime.datetime(2100, 3, 1), datetime.datetime(2026, 10, 25, 0, 0, 0), datetime.datetime(2026, 10, 24, 23, 59, 59, 999999)):
            self.assertIn(dt, c)
        self.assertGreaterEqual(len(c), 10000)
        self.assertGreater(sum(1 for dt in c if dt.microsecond == 0), 1000)
        self.assertGreater(sum(1 for dt in c if dt.microsecond != 0), 8000)
        self.assertEqual(sum(1 for dt in c if dt.month == 2 and dt.day == 29 and dt.hour == 12 and dt.minute == 34), sum(1 for y in range(1, 10000) if is_leap_oracle(y)))

    def test_the_oracle_agrees_with_the_plan_hand_values(self):
        self.assertEqual(datetime.date(1970, 1, 1).toordinal() - 1 + 366, DAYS_0000_TO_1970)
        self.assertEqual(DAYS_0000_TO_1970 * 1440, MINUTES_1970)
        self.assertEqual(o_b62(MINUTES_1970, 6), PLAN_1970_LEFT)
        self.assertEqual(o_text(datetime.datetime(1970, 1, 1)), PLAN_1970_LEFT + PLAN_1970_RIGHT)
        self.assertEqual(o_text(datetime.datetime(2026, 10, 25, 8, 35, 12, 123456)), T_2026_LEFT + T_2026_RIGHT)
        self.assertEqual(o_b62(59999999999, 7), MINUS_ONE_RIGHT)
        self.assertEqual(o_b62(62 ** 6 - 1, 6), MAX_6_MARKS)


class TestTheRealTool(unittest.TestCase):
    def test_a2_i_width(self):
        check_width(REAL)

    def test_a2_ii_round_trip_gives_back_the_exact_text(self):
        check_roundtrip(REAL)

    def test_a2_iii_known_values(self):
        check_known(REAL)

    def test_a2_iii_the_two_independent_routines_agree_on_the_plan_value(self):
        self.assertEqual(REAL.encode_ns(MINUTES_1970 * NS_PER_MINUTE), o_b62(MINUTES_1970, 6) + o_b62(0, 7))
        self.assertEqual(REAL.encode_ns(MINUTES_1970 * NS_PER_MINUTE)[:6], "187SE4")

    def test_a2_iv_order(self):
        check_order(REAL)

    def test_a2_v_before_the_split(self):
        check_before_split(REAL)

    def test_a2_vi_refusals_by_name(self):
        check_refusals(REAL)

    def test_the_calendar_agrees_with_the_standard_library_wherever_the_library_reaches(self):
        for dt in crafted()[:4000]:
            ns = o_ns(dt)
            self.assertEqual(REAL.to_ns(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second, dt.microsecond * 1000), ns)
            self.assertEqual(REAL.from_ns(ns), (dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second, dt.microsecond * 1000))
        for y in range(0, 2500):
            self.assertEqual(REAL.is_leap(y), (y % 4 == 0) and (y % 100 != 0 or y % 400 == 0))
            self.assertEqual(REAL._days_before_year(y + 1) - REAL._days_before_year(y), 366 if REAL.is_leap(y) else 365)
        self.assertTrue(REAL.is_leap(0) and REAL.is_leap(2000) and not REAL.is_leap(1900) and not REAL.is_leap(2100) and REAL.is_leap(2024))

    def test_every_day_from_year_minus_four_to_year_five_follows_the_one_before_it(self):
        ns = REAL.to_ns(-4, 1, 1)
        prev = REAL.from_ns(ns)
        for _ in range(9 * 366):
            ns += 86400 * 10 ** 9
            cur = REAL.from_ns(ns)
            self.assertEqual(REAL.to_ns(*cur), ns)
            expect = datetime.date(prev[0], prev[1], prev[2]) + datetime.timedelta(days=1) if 1 <= prev[0] < 9999 else None
            if expect is not None:
                self.assertEqual(cur[:3], (expect.year, expect.month, expect.day))
            prev = cur

    def test_a_refusal_never_leaves_a_partial_answer(self):
        for bad in ("2026-10-01T00:00:00Z", "junk", "2026-10-01T19:17:60+00:00"):
            with self.assertRaises(REAL.TimeCodecRefused):
                REAL.encode_iso(bad)
        self.assertTrue(issubclass(REAL.TimeCodecRefused, ValueError))


class TestTheCommand(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run([sys.executable, TOOL] + list(args), capture_output=True, text=True, timeout=60)

    def test_encode_and_decode_print_the_one_answer(self):
        r = self._run("encode", "1970-01-01T00:00:00+00:00")
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, PLAN_1970_LEFT + PLAN_1970_RIGHT + "\n", ""))
        r = self._run("decode", PLAN_1970_LEFT + PLAN_1970_RIGHT)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "1970-01-01T00:00:00+00:00\n", ""))
        r = self._run("encode", T_2026)
        self.assertEqual((r.returncode, r.stdout), (0, T_2026_LEFT + T_2026_RIGHT + "\n"))

    def test_a_refusal_exits_2_names_itself_on_stderr_and_prints_nothing_on_stdout(self):
        r = self._run("encode", "2026-10-01T00:00:00Z")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("no-fraction-Z-shape", r.stderr)
        r = self._run("decode", "187SE40000")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("wrong-width", r.stderr)
        self.assertEqual(self._run("encode").returncode, 2)
        self.assertEqual(self._run("bogus", "x").returncode, 2)


class TestPlants(unittest.TestCase):
    """Each plant is the live source with one term changed; the check named for it must red, and the same check must hold on the real tool."""

    def _plant(self, n):
        name = dict(CHECKS)
        self.assertIsNone(run_check(name[PLANT_REDS[n]], REAL), "the check holds on the real tool")
        m = plant_module(n)
        red = run_check(name[PLANT_REDS[n]], m)
        self.assertIsNotNone(red, "plant %d (%s) did not red check %s" % (n, PLANT_NAMES[n], PLANT_REDS[n]))

    def test_plant_1_truncation_in_place_of_floor_division_reds_the_before_the_split_check(self):
        self._plant(1)

    def test_plant_2_the_alphabet_lower_upper_digits_reds_the_order_check(self):
        self._plant(2)

    def test_plant_3_a_right_part_of_6_marks_reds_the_width_check(self):
        self._plant(3)

    def test_plant_4_1900_a_leap_year_reds_the_round_trip_check(self):
        self._plant(4)

    def test_plant_5_the_fraction_always_printed_reds_the_round_trip_check_on_the_microsecond_0_times(self):
        self._plant(5)
        m = plant_module(5)
        text = "2026-09-07T03:17:55+00:00"
        self.assertEqual(REAL.decode_iso(REAL.encode_iso(text)), text)
        self.assertEqual(m.decode_iso(m.encode_iso(text)), "2026-09-07T03:17:55.000000+00:00")


if __name__ == "__main__":
    unittest.main()
