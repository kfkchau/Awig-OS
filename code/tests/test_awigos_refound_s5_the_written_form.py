# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a small pure tool that writes one row of the translated founding pack as one text
# line in the owner's ruled written form, columns in a declared order separated by a space, ids written z. and a base62 birth number, times in 13 marks, a tab only when a payload follows,
# and reads the line back to the same row). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held world are only read. NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-S5 - THE NEW WRITTEN FORM HAS A WRITER AND A READER, AND EVERY ROW OF THE SCRATCH PACK GOES OUT AS A LINE AND COMES BACK THE SAME: tools/refound/line_form.py
(plan sha256 f777d5c3470f01d9240eb2d26c823cd5cf2afa1fc278204ee849248fe9cea7da. The binding read for tests/suite_classes.py is the tool's path: tools/refound/line_form.py.)

HOST ONLY. The scratch input is T2's output pack, regenerated here into a folder this module makes and removes by its explicit path: a COPY of the real pack, run through translate.py with T2's own
recorded TABLE.txt (the output's sha256 must equal the one T2's close recorded). The held world is only read (md5 before and after). Every expected value is typed by hand from the unit's
A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  T0  static: the tool carries the provenance header, none of the working words, no planning path; it imports only importlib, json, os, re and sys; it opens no file; this module carries none either.
  A0  the probes of the census, as regressions: the prefix table, the names of the five columns, the SEVEN UNBORN NAMES and that no row of the scratch pack has every name born, the four bare
      spellings, the declared order of three operations, that the chain hashes the record dict, and that the scratch pack's order is NOT the held world's seq order (3 of 276 positions).
  A2 (i)   ROUND TRIP    every row of the scratch pack goes out as a line and comes back field for field, with a crafted time triple. THE HONEST CAP: no row of the pack has all its names born, so the
                         round trip runs under a WHAT-IF table that the CALLER supplements with the seven unborn names at positions 277 to 283 (a labelled test input, not a birth the tool chose).
  A2 (ii)  THE NAMES     names and ids are a bijection, ids are z. and base62 with no leading zero, the first position is 1 and every position is the first row carrying the object.
  A2 (iii) THE TAB RULE  a row with a payload has exactly one tab; a row with none has none; an empty payload {} is refused.
  A2 (iv)  THE GLYPHS    an empty target, a NOT, a list, a colon detail and a kind mark each round-trip; a name or a time holding a glyph refuses by name.
  A2 (v)   THE 12-PIECE  form round-trips on crafted rows; lines of 9, 10 and 13 pieces refuse by name.
  A2 (vi)  THE SIZE REPORT's numbers equal a recount by a separate routine.
  A2 (vii) PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed: 1 the count from 0, 2 a tab on a row with no
           payload, 3 a time written by hand and not by the codec, 4 a glyph unescaped in a name.
"""
import ast
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "line_form.py")
CODEC = os.path.join(TOOLS, "time_codec.py")
TRANSLATE = os.path.join(TOOLS, "translate.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EVIDENCE = os.path.join(REPO, "planning", "evidence")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")

# ---- typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written) ----------------------------------------------------------------------------
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
PACK_OUT_SHA = "61899af6dc1f46c8c623ac1451ac526b425919d7a72f81dcb443416c75ce93de"      # T2's CLOSE.txt, the recorded sha256 of its pack-out.json
HELD_WORLD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
PREFIX_TABLE = {"grant:": 1, "intake:": 2, "op:": 99, "pack:": 27, "space:": 1, "system:": 3, "view:": 42, "window:": 2}
DISTINCT = {"actor": 2, "action": 10, "object": 273, "rule_cited": 5}
UNBORN = [("action", "CREATE-ACTOR", 2), ("action", "CREATE-INFO", 31), ("action", "CREATE-OP", 99), ("action", "CREATE-TUNNEL", 1), ("action", "CREATE-VIEW", 42),
          ("action", "FOUND-STORE", 1), ("actor", "PC_RUNTIME", 275)]
SPELLINGS = {("action", 109): "CREATE-RULE", ("action", 126): "GRANT", ("action", 163): "DECLARE-IO-WINDOW", ("action", 167): "DECLARE-INTAKE"}
BIRTHS = {"event-store": 1, "owner": 3, "ROOT-NEG-6": 9, "CAP-IS-LAW": 11, "BOOT-INT": 15, "DEV-LAW-BIND": 54, "DEV-LAW-INTAKE": 55, "op:CREATE-RULE": 109, "op:GRANT": 126}
WHAT_IF = {"FOUND-STORE": 277, "CREATE-ACTOR": 278, "PC_RUNTIME": 279, "CREATE-INFO": 280, "CREATE-TUNNEL": 281, "CREATE-OP": 282, "CREATE-VIEW": 283}
ORDER_OF = {   # object_param, payload_from, params keys (the pack's own declaration, A0 (iv))
    "op:FILE-XATTR-SET": ("path", ["path", "inode", "name", "value"], ["path", "inode", "name", "value", "provenance"]),
    "op:REGISTER-CAPABILITY": ("driver", ["driver", "device_class", "capabilities"], ["driver", "device_class", "capabilities"]),
    "op:GRANT": (None, ["grantee", "actions", "info", "space", "grant_id", "role"], ["grant_id", "grantee", "actions", "info", "space"]),
}
HELD_WORLD_SAME_POSITIONS = [1, 2, 3]
# the size numbers of the what-if run over the 276 scratch rows (A2 vi, taken by command, typed)
SIZE = {"rows": 276, "lines_bytes": 277784, "lines_bytes_without_times": 266192, "pieces_bytes": 17050, "payload_bytes": 260458, "id_pieces": 1104, "z_prefix_bytes": 2208, "json_compact_bytes": 289809, "json_indent2_bytes": 337942}


def read(path):
    with open(path, "rb") as f:
        return f.read()


def sha256(path):
    return hashlib.sha256(read(path)).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    try:
        spec.loader.exec_module(m)
    finally:
        sys.modules.pop(name, None)
    return m


def evidence_dir(prefix):
    hits = sorted(d for d in os.listdir(EVIDENCE) if d.startswith(prefix))
    assert len(hits) == 1, (prefix, hits)
    return os.path.join(EVIDENCE, hits[0])


# ---- the scratch input: T2's output pack, regenerated from a COPY of the real pack with T2's own recorded table --------------------------------------------------------------------------
SCRATCH_DIRS = []
STATE = {}


def scratch_rows():
    if "rows" in STATE:
        return STATE["rows"]
    d = tempfile.mkdtemp(prefix="awigos-s5-test-")
    SCRATCH_DIRS.append(d)
    copy = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy)
    t2 = evidence_dir("AWIG-REFOUND-T2-")
    c1 = evidence_dir("AWIG-REFOUND-C1-")
    out = os.path.join(d, "out")
    r = subprocess.run([sys.executable, "-I", "-B", TRANSLATE, "--pack", copy, "--table", os.path.join(t2, "TABLE.txt"), "--inventory", os.path.join(c1, "commands", "q4-paths.tsv"), "--out", out],
                       capture_output=True, timeout=120)
    assert r.returncode == 0, r.stderr.decode()[:500]
    pack_out = os.path.join(out, "pack-out.json")
    assert sha256(pack_out) == PACK_OUT_SHA, "the regenerated scratch input is not T2's recorded output"
    with open(pack_out, encoding="utf-8") as fh:
        doc = json.load(fh)
    STATE["rows"] = [r for step in doc["steps"] for r in step["records"]]
    return STATE["rows"]


def tearDownModule():
    for d in SCRATCH_DIRS:
        shutil.rmtree(d, ignore_errors=True)
    del SCRATCH_DIRS[:]
    STATE.clear()


def times_of(i):
    """A crafted time triple for row index i: isoformat's own writing (a microsecond of 0 prints with no fraction)."""
    base = datetime.datetime(2026, 9, 7, 3, 17, 55, 5546, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=7 * i)
    return (base.isoformat(), (base + datetime.timedelta(microseconds=23)).isoformat(), (base + datetime.timedelta(microseconds=26)).isoformat())


# ---- an independent base62 oracle (shares no line with the tool) ---------------------------------------------------------------------------------------------------------------------------
ORACLE_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def oracle_id(n):
    s = ""
    while n:
        s = ORACLE_ALPHABET[n % 62] + s
        n //= 62
    return "z." + (s or "0")


# ---- the crafted world for the glyph, tab and twelve-piece checks --------------------------------------------------------------------------------------------------------------------------
def crafted_rows(m):
    births = [{"object": o} for o in ("root", "op:MAKE", "alice", "bob", "team", "r1", "r2", "kindq", "refused", "op:A-B_C:D")]
    use = [
        {"actor": "root", "action": "MAKE", "object": "alice", "rule_cited": "r1"},                                                     # no target, no payload
        {"actor": "root", "action": "MAKE", "object": "alice", "rule_cited": "r1", "payload": {"role": "x", "n": [1, 2], "t": "a\tb"}},  # a payload; a tab inside quoted text
        {"actor": "root", "action": "MAKE", "object": m.Not("alice"), "target": "team", "rule_cited": "r1"},                            # NOT
        {"actor": "root", "action": "MAKE", "object": ["alice", "bob"], "target": "team", "rule_cited": ["r1", "r2"]},                 # lists
        {"actor": "root", "action": "MAKE", "object": m.Detailed("alice", "sha256:0f0f"), "target": m.Detailed("team", "s2f"), "rule_cited": "r1"},   # the one detail
        {"actor": m.Kind("kindq", "root"), "action": m.Kind("refused", "MAKE"), "object": "alice", "rule_cited": "r1"},                 # kind marks
        {"actor": "root", "action": "MAKE", "object": m.Not(m.Detailed("alice", "s2f")), "target": None, "rule_cited": "r1"},           # NOT over a detail, an explicit empty target
    ]
    return births, use


def crafted_table(m):
    births, use = crafted_rows(m)
    return m.names_to_ids(births + use), use


def same_row(a, b):
    """field for field; an empty field and an absent field are the same (the form leaves the underscore for both)."""
    keys = set(a) | set(b)
    return all(a.get(k) == b.get(k) for k in keys)


# ---- the checks: each takes a tool module and returns None when it holds, raises when it does not --------------------------------------------------------------------------------------------
def check_round_trip_real(m):
    """A2 (i) under the what-if table: every scratch row out as a line and back the same, one tab each (every row has a payload), the times back as written."""
    rows = scratch_rows()
    table = m.names_to_ids(rows).supplemented(WHAT_IF)
    assert len(rows) == 276
    for i, row in enumerate(rows):
        t = times_of(i)
        line = m.encode_row(row, table, t)
        assert line.endswith("\n") and line.count("\n") == 1
        assert line.count("\t") == 1, "row %d: %d tabs" % (i + 1, line.count("\t"))
        back, tb, chain = m.decode_line(line, table)
        assert back == row, "row %d does not come back the same" % (i + 1)
        assert tb == t, "row %d times: %r != %r" % (i + 1, tb, t)
        assert chain is None


def check_names(m):
    """A2 (ii): the table over the scratch rows."""
    rows = scratch_rows()
    table = m.names_to_ids(rows)
    first = {}
    for i, r in enumerate(rows, 1):
        first.setdefault(r["object"], i)
    assert table.births == first, "the births are not the first row carrying each object, counted from 1"
    assert min(table.births.values()) == 1 and table.births["event-store"] == 1
    ids = [table.id_of(n) for n in table.births]
    assert len(set(ids)) == len(ids) == len(table.births), "names and ids are not a bijection"
    for n, p in table.births.items():
        assert table.id_of(n) == oracle_id(p), (n, p)
        assert re.fullmatch(r"z\.[1-9A-Za-z][0-9A-Za-z]*", table.id_of(n)), table.id_of(n)
        assert table.names[p] == n
    tsv = table.to_tsv().split("\n")
    assert tsv[0] == "name\tid\trow\tas_written" and len(tsv) == len(table.births) + 2 and tsv[-1] == ""
    assert tsv[1].split("\t")[:3] == ["event-store", "z.1", "1"]


def check_tab(m):
    """A2 (iii): one tab with a payload, none without; {} refused."""
    table, use = crafted_table(m)
    t = times_of(0)
    no_payload = m.encode_row(use[0], table, t)
    assert "\t" not in no_payload and no_payload.endswith(" " + m.time_codec.encode_iso(t[2]) + "\n"), repr(no_payload)
    with_payload = m.encode_row(use[1], table, t)
    assert with_payload.count("\t") == 1
    head, payload = with_payload.rstrip("\n").split("\t")
    assert len(head.split(" ")) == 8 and json.loads(payload) == use[1]["payload"] and payload == json.dumps(use[1]["payload"], separators=(",", ":"), ensure_ascii=False)
    for bad_row in (dict(use[0], payload={}),):
        try:
            m.encode_row(bad_row, table, t)
        except m.LineFormRefused as e:
            assert e.name == "empty-payload-object", e.name
        else:
            raise AssertionError("an empty payload object was written")
    for bad_line, name in ((no_payload.rstrip("\n") + "\t{}\n", "empty-payload-object"), (no_payload.rstrip("\n") + "\t\n", "payload-missing-after-tab"),
                           (no_payload.rstrip("\n") + '\t{"a": 1}\n', "payload-not-compact"), (no_payload.rstrip("\n") + '\t[1]\n', "payload-not-an-object"),
                           (no_payload.rstrip("\n") + '\t{"a":1}x\n', "payload-not-an-object")):
        try:
            m.decode_line(bad_line, table)
        except m.LineFormRefused as e:
            assert e.name == name, (bad_line, e.name)
        else:
            raise AssertionError("a bad payload was read: %r" % bad_line)
    back, tb, _ = m.decode_line(no_payload, table)
    assert "payload" not in back and back == {k: v for k, v in use[0].items()}


def check_glyphs(m):
    """A2 (iv): the glyph forms round-trip; a name or a time holding a glyph refuses by name."""
    table, use = crafted_table(m)
    for i, row in enumerate(use):
        t = times_of(i)
        line = m.encode_row(row, table, t)
        back, tb, _ = m.decode_line(line, table)
        assert same_row(back, row), (i, back, row)
        assert tb == t
    heads = [m.encode_row(r, table, times_of(0)).split(" ") for r in use]
    assert heads[0][3] == "_"                                                       # the empty target
    assert heads[2][2].startswith("!") and ";" in heads[3][2] and ";" in heads[3][4]  # NOT, lists
    assert ":s2f" in heads[4][3] and ":sha256:0f0f" in heads[4][2]                   # the one detail
    assert "-" in heads[5][0] and "-" in heads[5][1]                                 # kind marks
    for bad in ("a b", "a;b", "a!b", "a\tb", "a\nb", "a\rb"):
        try:
            m.names_to_ids([{"object": bad}])
        except m.LineFormRefused as e:
            assert e.name == "glyph-in-name" and e.listing, (bad, e.name)
        else:
            raise AssertionError("a name holding a glyph was taken: %r" % bad)
    for ok in ("op:A-B_C:D", "PC_RUNTIME", "device-io@block"):
        assert m.names_to_ids([{"object": ok}]).births == {ok: 1}
    base = m.encode_row(use[0], table, times_of(0)).rstrip("\n").split(" ")
    for bad_time in ("-000000000001X", "0000000_00001", "000000!000001", "000000:000001", "00000;0000001", "0000 0000000"):
        pieces = list(base)
        pieces[5] = bad_time
        try:
            m.decode_line(" ".join(pieces), table)
        except m.LineFormRefused as e:
            assert e.name in ("glyph-in-time", "empty-piece", "wrong-piece-count"), (bad_time, e.name)
            if " " not in bad_time:
                assert e.name == "glyph-in-time", (bad_time, e.name)
        else:
            raise AssertionError("a time holding a glyph was read: %r" % bad_time)
    for bad_detail in ("a b", "a;b", "a!b", "a_b", ""):
        try:
            m.encode_row(dict(use[0], object=m.Detailed("alice", bad_detail)), table, times_of(0))
        except m.LineFormRefused as e:
            assert e.name == "glyph-in-detail", e.name
        else:
            raise AssertionError("a detail holding a glyph was written: %r" % bad_detail)


def check_twelve(m):
    """A2 (v): the 12-piece form round-trips; 9, 10 and 13 pieces refuse by name; the two forms are never read as each other."""
    table, use = crafted_table(m)
    chain = ("sha256:ab12cd34", "pending", "pending", "_")
    for i, row in enumerate(use):
        t = times_of(i)
        line = m.encode_row(row, table, t, chain=chain)
        head = line.rstrip("\n").split("\t")[0]
        assert len(head.split(" ")) == 12 and head.split(" ")[8:] == list(chain)
        back, tb, c = m.decode_line(line, table, sealed=True)
        assert same_row(back, row) and tb == t and c == chain
    plain = m.encode_row(use[1], table, times_of(0))
    sealed = m.encode_row(use[1], table, times_of(0), chain=chain)

    def with_extra(line, n):
        head, tab, rest = line.rstrip("\n").partition("\t")
        return head + (" z.1" * n) + tab + rest + "\n"
    for n in (1, 2, 5):                                  # 9, 10 and 13 pieces
        line = with_extra(plain, n)
        assert len(line.split("\t")[0].split(" ")) == 8 + n
        for sealed_flag in (False, True):
            try:
                m.decode_line(line, table, sealed=sealed_flag)
            except m.LineFormRefused as e:
                assert e.name == "wrong-piece-count", e.name
            else:
                raise AssertionError("a line of %d pieces was read" % (8 + n))
    for line, flag in ((plain, True), (sealed, False)):
        try:
            m.decode_line(line, table, sealed=flag)
        except m.LineFormRefused as e:
            assert e.name == "wrong-piece-count"
        else:
            raise AssertionError("one form was read as the other")
    for bad_chain in (("a", "b", "c"), ("a", "b", "c", ""), ("a", "b", "c d", "e"), "abcd"):
        try:
            m.encode_row(use[0], table, times_of(0), chain=bad_chain)
        except m.LineFormRefused as e:
            assert e.name == "bad-chain-pieces"
        else:
            raise AssertionError("bad chain pieces were written: %r" % (bad_chain,))


def recount(rows, lines):
    """The separate routine: one pass, no helper of the tool."""
    total = sum(len(l.encode("utf-8")) for l in lines)
    heads = [l.split("\t", 1)[0] for l in lines]
    return {
        "rows": len(lines), "lines_bytes": total, "lines_bytes_without_times": total - 42 * len(lines), "pieces_bytes": sum(len(h.encode("utf-8")) for h in heads),
        "payload_bytes": sum(len(l.encode("utf-8")) - len(h.encode("utf-8")) - 1 for l, h in zip(lines, heads)),
        "id_pieces": sum(h.count(".") for h in heads), "z_prefix_bytes": 2 * sum(h.count(".") for h in heads),
        "json_compact_bytes": sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in rows),
        "json_indent2_bytes": sum(len(json.dumps(r, indent=2, ensure_ascii=False).encode("utf-8")) for r in rows),
    }


def whatif_lines(m):
    rows = scratch_rows()
    table = m.names_to_ids(rows).supplemented(WHAT_IF)
    return rows, [m.encode_row(r, table, times_of(i)) for i, r in enumerate(rows)]


def check_size(m):
    """A2 (vi): the report's numbers equal the recount (and the lines' bytes are the lines' bytes)."""
    rows, lines = whatif_lines(m)
    rep = m.size_report(rows, lines)
    again = recount(rows, lines)
    for k, v in again.items():
        assert rep[k] == v, (k, rep[k], v)
    assert rep["time_bytes"] == 42 * len(rows)
    assert rep["lines_bytes"] == rep["pieces_bytes"] + rep["payload_bytes"] + len(rows)   # the pieces, the tab and payload, the new line


CHECKS = [("round_trip", check_round_trip_real), ("names", check_names), ("tab", check_tab), ("glyphs", check_glyphs), ("twelve", check_twelve), ("size", check_size)]


def run_check(fn, m):
    try:
        fn(m)
    except BaseException as e:      # a plant may break the tool in any way; the check must still say red
        return "%s: %s" % (type(e).__name__, str(e)[:160])
    return None


# ---- the plants: the live source with ONE term changed ---------------------------------------------------------------------------------------------------------------------------------
PLANT_TERMS = {
    1: ("\nFIRST_POSITION = 1\n", "\nFIRST_POSITION = 0\n"),
    2: (' + (TAB + payload_text if payload_text is not None else "") + "\\n"', ' + (TAB + (payload_text or "")) + "\\n"'),
    3: ("marks = time_codec.encode_iso(text)", 'marks = "".join(c for c in text if c.isdigit())[:13].ljust(13, "0")'),
    4: ("NAME_FORBIDDEN = SEPARATORS + NOT + LISTMARK", 'NAME_FORBIDDEN = ""'),
}
PLANT_NAMES = {1: "the count from 0", 2: "a tab on a row with no payload", 3: "a time written by hand and not by the codec", 4: "a glyph unescaped in a name"}
PLANT_REDS = {1: "names", 2: "tab", 3: "round_trip", 4: "glyphs"}


def plant_module(n):
    old, new = PLANT_TERMS[n]
    src = read(TOOL).decode("utf-8")
    assert src.count(old) == 1, "plant %d term occurs %d times" % (n, src.count(old))
    d = tempfile.mkdtemp(prefix="awigos-s5-plant-")
    try:
        shutil.copyfile(CODEC, os.path.join(d, "time_codec.py"))     # the plant sits beside its own copy of the codec, which it loads by its own folder
        path = os.path.join(d, "line_form_plant%d.py" % n)
        with open(path, "w", encoding="utf-8") as f:
            f.write(src.replace(old, new))
        return load(path, "line_form_plant%d" % n)
    finally:
        shutil.rmtree(d, ignore_errors=True)


REAL = load(TOOL, "line_form_real_s5")


class TestT0Static(unittest.TestCase):
    def test_the_tool_and_this_module_carry_the_header_and_no_working_word_and_the_tool_no_planning_path(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", src, re.I))
        self.assertNotIn("planning/", src)
        tst = read(os.path.join(HERE, os.path.basename(__file__))).decode("utf-8")
        self.assertTrue(tst.startswith("# Awig OS provenance"))
        self.assertIsNone(re.search(r"gov[-_]?os", tst, re.I))

    def test_the_tool_imports_only_importlib_json_os_re_sys_and_opens_no_file(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        mods, calls = set(), set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add((node.module or "").split(".")[0])
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.add(node.func.id)
        self.assertEqual(mods, {"importlib", "json", "os", "re", "sys"})
        self.assertFalse(calls & {"open", "exec", "eval", "compile", "__import__"}, calls)

    def test_each_plant_term_occurs_exactly_once(self):
        src = read(TOOL).decode("utf-8")
        for n, (old, _new) in PLANT_TERMS.items():
            self.assertEqual(src.count(old), 1, "plant %d term %r" % (n, old))

    def test_the_constants_are_the_ruled_marks(self):
        self.assertEqual((REAL.EMPTY, REAL.NOT, REAL.DETAIL, REAL.JOIN, REAL.LISTMARK, REAL.TAB, REAL.ID_FAMILY), ("_", "!", ":", "-", ";", "\t", "z."))
        self.assertEqual(REAL.ALPHABET, ORACLE_ALPHABET)
        self.assertEqual((REAL.PIECES_PLAIN, REAL.PIECES_SEALED, REAL.FIRST_POSITION), (8, 12, 1))
        self.assertEqual(REAL.COLUMNS, ("actor", "action", "object", "target", "rule_cited"))
        self.assertEqual(REAL.KIND_PREFIXES, tuple(sorted(PREFIX_TABLE)))     # the table printed from the pack by A0 (ii)

    def test_the_tool_refuses_writing_nothing_and_has_no_command_line(self):
        src = read(TOOL).decode("utf-8")
        self.assertNotIn("__main__", src)
        self.assertNotIn("argv", src)


class TestA0Probes(unittest.TestCase):
    def test_the_scratch_input_is_t2s_recorded_output_and_the_real_pack_is_untouched(self):
        rows = scratch_rows()
        self.assertEqual(len(rows), 276)
        self.assertEqual(sha256(PACK), PACK_SHA)

    def test_the_prefix_table_printed_from_the_pack(self):
        counts = {}
        for r in scratch_rows():
            if ":" in r["object"]:
                p = r["object"].split(":", 1)[0] + ":"
                counts[p] = counts.get(p, 0) + 1
        self.assertEqual(counts, PREFIX_TABLE)

    def test_the_names_of_the_five_columns(self):
        rows = scratch_rows()
        for col, n in DISTINCT.items():
            self.assertEqual(len(set(r[col] for r in rows)), n, col)
        self.assertEqual(set(r.get("target") for r in rows), {None})
        table = REAL.names_to_ids(rows)
        self.assertEqual(len(table.births), 273)
        for name, pos in BIRTHS.items():
            self.assertEqual(table.births[name], pos, name)
        self.assertEqual(table.ambiguous, [])
        self.assertEqual(table.spellings, SPELLINGS)

    def test_the_unborn_names_are_listed_and_no_row_has_every_name_born(self):
        rows = scratch_rows()
        table = REAL.names_to_ids(rows)
        self.assertEqual(sorted(table.unborn), UNBORN)
        born, other = REAL.split_rows(rows, table)
        self.assertEqual((len(born), len(other)), (0, 276))
        self.assertEqual(set(name for _i, name, _why in other), {"unborn-name"})
        try:
            REAL.encode_row(rows[1], table, times_of(0))
        except REAL.LineFormRefused as e:
            self.assertEqual(e.name, "unborn-name")
            self.assertEqual(sorted(e.listing), ["action CREATE-ACTOR", "actor PC_RUNTIME"])
        else:
            self.fail("a row with unborn names was written")

    def test_the_strict_answer_refuses_by_name_and_lists_every_unborn_name(self):
        table = REAL.names_to_ids(scratch_rows())
        with self.assertRaises(REAL.LineFormRefused) as cm:
            table.require_all_born()
        self.assertEqual(cm.exception.name, "unborn-name")
        self.assertEqual(sorted(cm.exception.listing), sorted("%s %s (%d rows)" % u for u in UNBORN))
        table.supplemented(WHAT_IF).require_all_born()          # nothing unborn left under the what-if table: no refusal

    def test_the_tool_chooses_no_birth_the_what_if_is_the_callers_and_a_clash_refuses(self):
        table = REAL.names_to_ids(scratch_rows())
        self.assertNotIn("PC_RUNTIME", table.births)
        wide = table.supplemented(WHAT_IF)
        self.assertEqual(wide.unborn, [])
        self.assertNotIn("PC_RUNTIME", table.births)            # the table built from rows is unchanged
        self.assertEqual(len(table.unborn), 7)
        for bad in ({"PC_RUNTIME": 1}, {"PC_RUNTIME": 279, "CREATE-OP": 279}, {"owner": 300}, {"X": 0}):
            with self.assertRaises(REAL.LineFormRefused) as cm:
                table.supplemented(bad)
            self.assertEqual(cm.exception.name, "id-collision")

    def test_the_declared_order_of_three_operations_as_the_pack_carries_it(self):
        by_obj = {r["object"]: r for r in scratch_rows() if r["action"] == "CREATE-OP"}
        for name, (op, pf, params) in ORDER_OF.items():
            d = by_obj[name]["payload"]["definition"]
            self.assertEqual((d.get("object_param"), d.get("payload_from"), list(d["params"])), (op, pf, params), name)


    @unittest.skipUnless(os.path.exists(HELD_WORLD), "the held world is not on this machine")
    def test_the_scratch_packs_order_is_not_the_held_worlds_seq_order_only_three_positions_agree(self):
        before = hashlib.md5(read(HELD_WORLD)).hexdigest()
        self.assertEqual(before, HELD_WORLD_MD5)
        world = [json.loads(l) for l in read(HELD_WORLD).decode("utf-8").split("\n") if l.strip()]
        rows = scratch_rows()
        key = lambda r: (r.get("actor"), r.get("action"), r.get("object"), r.get("rule_cited"))
        same = [i + 1 for i in range(len(rows)) if world[i].get("seq") == i + 1 and key(world[i]) == key(rows[i])]
        self.assertEqual(same, HELD_WORLD_SAME_POSITIONS)
        self.assertEqual(hashlib.md5(read(HELD_WORLD)).hexdigest(), before)


class TestTheRealChecks(unittest.TestCase):
    def test_a2_i_the_round_trip_of_every_scratch_row_under_the_what_if_table(self):
        self.assertIsNone(run_check(check_round_trip_real, REAL))

    def test_a2_i_the_first_line_is_the_hand_value(self):
        rows = scratch_rows()
        table = REAL.names_to_ids(rows).supplemented(WHAT_IF)
        line = REAL.encode_row(rows[0], table, times_of(0))
        head, payload = line.rstrip("\n").split("\t")
        # FOUND-STORE (what-if 277 = 4T), owner born at 3, object event-store at 1, no target, BOOT-INT at 15 (F), then the three crafted times
        self.assertEqual(head.split(" ")[:5], ["z.3", "z.4T", "z.1", "_", "z.F"])
        self.assertEqual(len(head.split(" ")), 8)
        self.assertTrue(payload.startswith('{"ground":'))

    def test_a2_ii_the_names(self):
        self.assertIsNone(run_check(check_names, REAL))

    def test_a2_iii_the_tab_rule(self):
        self.assertIsNone(run_check(check_tab, REAL))

    def test_a2_iv_the_glyphs(self):
        self.assertIsNone(run_check(check_glyphs, REAL))

    def test_a2_v_the_twelve_piece_form_and_the_wrong_counts(self):
        self.assertIsNone(run_check(check_twelve, REAL))

    def test_a2_vi_the_size_report_equals_the_recount(self):
        self.assertIsNone(run_check(check_size, REAL))

    def test_a2_vi_the_size_numbers_typed_from_the_run(self):
        rows, lines = whatif_lines(REAL)
        rep = REAL.size_report(rows, lines)
        for k, v in SIZE.items():
            self.assertEqual(rep[k], v, k)

    def test_the_lines_are_deterministic_and_the_time_triple_is_what_the_codec_gives(self):
        rows, a = whatif_lines(REAL)
        _rows, b = whatif_lines(REAL)
        self.assertEqual(a, b)
        t = times_of(0)
        head = a[0].split("\t")[0].split(" ")
        self.assertEqual(head[5:], [REAL.time_codec.encode_iso(x) for x in t])
        self.assertTrue(all(len(p) == 13 for p in head[5:]))

    def test_the_decoded_names_go_through_the_columns_own_spelling(self):
        rows = scratch_rows()
        table = REAL.names_to_ids(rows).supplemented(WHAT_IF)
        grant = [i for i, r in enumerate(rows) if r["action"] == "GRANT"][0]
        line = REAL.encode_row(rows[grant], table, times_of(0))
        self.assertEqual(line.split(" ")[1], oracle_id(126))                    # the action GRANT is the thing born by op:GRANT, at 126
        self.assertEqual(REAL.decode_line(line, table)[0]["action"], "GRANT")
        self.assertEqual(table.spell("object", 126), "op:GRANT")                # the object column keeps the whole name
        with self.assertRaises(REAL.LineFormRefused) as cm:                     # the bare spelling in a column the table did not register
            table.resolve("rule_cited", "GRANT")
        self.assertEqual(cm.exception.name, "spelling-not-in-table")

    def test_refusals_by_name(self):
        table, use = crafted_table(REAL)
        t = times_of(0)
        cases = [
            (dict(use[0], bogus=1), "unknown-field"), (dict(use[0], actor=None), "required-piece-empty"), (dict(use[0], object=["alice"]), "list-of-fewer-than-two"),
            (dict(use[0], rule_cited=REAL.Not("r1")), "mark-not-allowed-in-column"), (dict(use[0], actor=["root", "bob"]), "mark-not-allowed-in-column"),
            (dict(use[0], object="nobody"), "unborn-name"), (dict(use[0], payload=[1]), "payload-not-an-object"), (dict(use[0], object=REAL.Not(REAL.Not("alice"))), "bad-nesting-of-marks"),
        ]
        for row, name in cases:
            with self.assertRaises(REAL.LineFormRefused, msg=name) as cm:
                REAL.encode_row(row, table, t)
            self.assertEqual(cm.exception.name, name)
        for bad_times, name in ((("2026-09-07T03:17:55Z",) * 3, "time-no-fraction-Z-shape"), (("x",) * 3, "time-other-shape"), (("2026-09-07T03:17:55+00:00",) * 2, "bad-time-triple")):
            with self.assertRaises(REAL.LineFormRefused) as cm:
                REAL.encode_row(use[0], table, bad_times)
            self.assertEqual(cm.exception.name, name)
        for bad_id in ("z.0", "z.", "z.01", "y.5", "z.5_", "5"):
            with self.assertRaises(REAL.LineFormRefused) as cm:
                REAL.parse_id(bad_id)
            self.assertEqual(cm.exception.name, "bad-id")
        line = REAL.encode_row(use[0], table, t)
        for bad_line, name in ((line.replace(" ", "  ", 1), "empty-piece"), (line.rstrip("\n") + "\nx\n", "more-than-one-line"), ("z.1 z.1 z.1", "wrong-piece-count"),
                               (line.replace("z.", "z.9999", 1), "unknown-id"), (" ".join(["_"] + line.split(" ")[1:]), "required-piece-empty"), (5, "not-a-text")):
            with self.assertRaises(REAL.LineFormRefused, msg=name) as cm:
                REAL.decode_line(bad_line, table)
            self.assertEqual(cm.exception.name, name)

    def test_the_born_rows_of_a_crafted_pack_all_go_out_and_come_back(self):
        births = [{"object": "a"}, {"object": "op:B"}, {"object": "r"}]
        rows = births + [{"actor": "a", "action": "B", "object": "a", "rule_cited": "r", "payload": {"k": "v"}}]
        table = REAL.names_to_ids(rows)
        born, other = REAL.split_rows(rows, table)
        self.assertEqual((born, other), ([0, 1, 2, 3], []))
        line = REAL.encode_row(rows[3], table, times_of(1))
        self.assertEqual(REAL.decode_line(line, table)[0], rows[3])


KEPT_LOADS = []


def counting_load():
    """A fresh load of the tool (its own copy of the codec, loaded by path inside it) whose codec's decode_iso counts the pieces it is asked for; the real tool's codec is not touched."""
    KEPT_LOADS.append(1)
    m = load(TOOL, "line_form_kept_%d" % len(KEPT_LOADS))
    calls = []
    inner = m.time_codec.decode_iso

    def counting(piece):
        calls.append(piece)
        return inner(piece)
    m.time_codec.decode_iso = counting
    return m, calls


def kept_of(m):
    """The pieces a load of the tool has kept (an empty mapping for a tool that keeps none)."""
    return getattr(m, "_TIME_TEXTS", {})


def time_pieces_of(line):
    """The three time pieces of a plain line, cut by a routine of this module (the space, then the three after the five columns)."""
    return line.rstrip("\n").split("\t")[0].split(" ")[5:8]


class TestTheTimeTextIsKept(unittest.TestCase):
    """The time text of a piece is decoded once for its text in a process: a later call with the same text returns the kept string; a refused piece is never kept."""

    def test_a_piece_decoded_twice_gives_equal_strings_and_the_codec_is_called_once_for_it(self):
        m, calls = counting_load()
        table, use = crafted_table(m)
        line = m.encode_row(use[0], table, times_of(0))
        pieces = time_pieces_of(line)
        self.assertEqual(len(set(pieces)), 3)
        first = m.decode_line(line, table)[1]
        second = m.decode_line(line, table)[1]
        self.assertEqual(first, second)
        self.assertEqual(first, times_of(0))
        self.assertTrue(all(isinstance(t, str) for t in second))
        self.assertEqual(sorted(calls), sorted(pieces), "the codec is asked once for each of the three pieces, not again")

    def test_a_refused_piece_is_refused_on_both_of_two_calls_with_the_same_name_and_is_never_kept(self):
        m, calls = counting_load()
        table, use = crafted_table(m)
        line = m.encode_row(use[0], table, times_of(0))
        for bad, name in (("x", "time-wrong-width"), ("0000000000000", "time-year-before-1"), ("zzzzzzzzzzzzz", "time-right-part-over-59999999999")):
            pieces = line.rstrip("\n").split(" ")
            pieces[6] = bad
            bad_line = " ".join(pieces)
            kept_before = dict(kept_of(m))
            before = len(calls)
            seen = []
            for _ in range(2):
                with self.assertRaises(m.LineFormRefused) as cm:
                    m.decode_line(bad_line, table)
                seen.append((cm.exception.name, cm.exception.reason, cm.exception.listing))
            self.assertEqual(seen[0], seen[1])
            self.assertEqual(seen[0][0], name)
            self.assertEqual(seen[0][2], [bad])
            self.assertEqual([c for c in calls[before:] if c == bad], [bad, bad], "the codec is reached on each call for the refused piece: a refusal is not kept")
            self.assertNotIn(bad, kept_of(m))
            self.assertEqual(set(kept_of(m)) - set(kept_before) - {pieces[5]}, set(), "only the good first time piece of the line is kept")
        self.assertEqual(m.decode_line(line, table)[1], times_of(0), "a good line is read after the refusals")

    def test_a_piece_with_a_mark_is_refused_before_the_codec_is_reached_on_every_call_and_is_never_kept(self):
        m, calls = counting_load()
        for bad in ("2026-09-07T03:17:55+00:00", "a b", "a\tb", "x_", "x!", "x;", "x:", "x-", "x\n"):
            for _ in range(2):
                with self.assertRaises(m.LineFormRefused) as cm:
                    m._time_text(bad)
                self.assertEqual(cm.exception.name, m.GLYPH_IN_TIME)
                self.assertEqual(cm.exception.listing, [bad])
        self.assertEqual(calls, [])
        self.assertEqual(kept_of(m), {})

    def test_the_kept_count_after_a_decode_of_a_whole_copy_equals_its_distinct_time_pieces_and_a_second_pass_asks_the_codec_nothing(self):
        m, calls = counting_load()
        rows = scratch_rows()
        table = m.names_to_ids(rows).supplemented(WHAT_IF)
        lines = [m.encode_row(row, table, times_of(i // 2)) for i, row in enumerate(rows)]      # two rows share each time triple
        distinct = set(p for line in lines for p in time_pieces_of(line))
        self.assertEqual(len(distinct), 414)
        self.assertEqual(kept_of(m), {})
        for expect in (False, True):
            for i, line in enumerate(lines):
                self.assertEqual(m.decode_line(line, table)[1], times_of(i // 2))
            if not expect:
                self.assertEqual(len(kept_of(m)), len(distinct))
                self.assertEqual(set(kept_of(m)), distinct)
                self.assertEqual(sorted(calls), sorted(distinct), "the codec is asked once for each distinct piece over 828 uses")
                done = len(calls)
        self.assertEqual(len(calls), done, "the second pass over the whole copy asks the codec nothing")
        self.assertEqual(len(kept_of(m)), len(distinct))

    def test_two_loads_of_the_tool_keep_their_own_pieces(self):
        a, calls_a = counting_load()
        b, calls_b = counting_load()
        table, use = crafted_table(a)
        line = a.encode_row(use[0], table, times_of(3))
        a.decode_line(line, table)
        self.assertEqual(len(kept_of(a)), 3)
        self.assertEqual(kept_of(b), {})
        table_b, _ = crafted_table(b)
        self.assertEqual(b.decode_line(line, table_b)[1], times_of(3))
        self.assertEqual(sorted(calls_b), sorted(time_pieces_of(line)))


    def test_plant_a_key_of_the_first_ten_characters_gives_a_wrong_time_text_where_pieces_share_them(self):
        """The live source with the kept strings keyed by the first ten characters of a piece: the three crafted pieces of one line share those ten characters, so the plant gives one text for all three."""
        def times_back(m):
            table, use = crafted_table(m)
            t = times_of(0)
            assert m.decode_line(m.encode_row(use[0], table, t), table)[1] == t
        src = read(TOOL).decode("utf-8")
        pairs = (("kept = _TIME_TEXTS.get(piece)", "kept = _TIME_TEXTS.get(piece[:10])"), ("_TIME_TEXTS[piece] = text", "_TIME_TEXTS[piece[:10]] = text"))
        for old, new in pairs:
            self.assertEqual(src.count(old), 1, old)
            src = src.replace(old, new)
        table, use = crafted_table(REAL)
        pieces = time_pieces_of(REAL.encode_row(use[0], table, times_of(0)))
        self.assertEqual((len(set(pieces)), len(set(p[:10] for p in pieces))), (3, 1))
        times_back(REAL)
        d = tempfile.mkdtemp(prefix="awigos-s5-plant-keyed-")
        try:
            shutil.copyfile(CODEC, os.path.join(d, "time_codec.py"))
            path = os.path.join(d, "line_form_plant_keyed.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write(src)
            plant = load(path, "line_form_plant_keyed")
        finally:
            shutil.rmtree(d, ignore_errors=True)
        with self.assertRaises(AssertionError):
            times_back(plant)


def counting_encode_load():
    """A fresh load of the tool (its own copy of the codec, loaded by path inside it) whose codec's encode_iso counts the texts it is asked for; the real tool's codec is not touched."""
    KEPT_LOADS.append(1)
    m = load(TOOL, "line_form_marks_%d" % len(KEPT_LOADS))
    calls = []
    inner = m.time_codec.encode_iso

    def counting(text):
        calls.append(text)
        return inner(text)
    m.time_codec.encode_iso = counting
    return m, calls, inner


def marks_of(m):
    """The marks a load of the tool has kept for time texts (an empty mapping for a tool that keeps none)."""
    return getattr(m, "_TIME_MARKS", {})


class TestTheTimeMarksAreKept(unittest.TestCase):
    """The marks of a time text are encoded once for the text in a process: a later call with the same text returns the kept marks; a refused text is never kept."""

    def test_a_text_encoded_twice_gives_equal_marks_and_the_codec_is_called_once_for_it(self):
        m, calls, inner = counting_encode_load()
        text = times_of(0)[0]
        first = m._time_piece(text)
        second = m._time_piece(text)
        self.assertEqual(first, second)
        self.assertEqual(first, inner(text))
        self.assertIsInstance(second, str)
        self.assertEqual(calls[:1], [text])
        self.assertEqual(len([c for c in calls if c == text]), 1, "the codec is asked once for the text, not again")
        self.assertEqual(marks_of(m), {text: first})

    def test_a_row_encoded_twice_asks_the_codec_for_each_of_its_three_texts_once(self):
        m, calls, _ = counting_encode_load()
        table, use = crafted_table(m)
        t = times_of(2)
        a = m.encode_row(use[0], table, t)
        before = len(calls)
        b = m.encode_row(use[0], table, t)
        self.assertEqual(a, b)
        self.assertEqual(len(calls), before, "the second encode of the row asks the codec nothing")
        self.assertEqual(sorted(c for c in calls if c in t), sorted(t))
        self.assertEqual(m.decode_line(a, table)[1], t)

    def test_a_refused_text_is_refused_on_both_of_two_calls_with_the_same_name_and_reaches_the_codec_each_time(self):
        m, calls, inner = counting_encode_load()
        good = times_of(0)[0]
        bad_texts = ("x", "", "2026-09-07T03:17:55Z", "2026-09-07T03:17:55.123456Z", "2026-09-07T03:17:55.000000+00:00", "0000-01-01T00:00:00+00:00", "2026-13-45T03:17:55+00:00", good + " ")
        for bad in bad_texts:
            try:
                inner(bad)
            except m.time_codec.TimeCodecRefused as e:
                name = "time-" + e.name
            else:
                self.fail("the codec took %r" % bad)
            before = len(calls)
            seen = []
            for _ in range(2):
                with self.assertRaises(m.LineFormRefused) as cm:
                    m._time_piece(bad)
                seen.append((cm.exception.name, cm.exception.reason, cm.exception.listing))
            self.assertEqual(seen[0], seen[1])
            self.assertEqual(seen[0][0], name)
            self.assertEqual(seen[0][2], [bad])
            self.assertEqual(calls[before:], [bad, bad], "the codec is reached on each call for the refused text: a refusal is not kept")
            self.assertNotIn(bad, marks_of(m))
        self.assertEqual(marks_of(m), {})
        self.assertEqual(m._time_piece(good), inner(good), "a good text is encoded after the refusals")

    def test_a_text_whose_marks_would_hold_a_glyph_is_refused_on_every_call_and_never_kept(self):
        m, calls, _ = counting_encode_load()
        for glyph_marks in ("0000000000_00", "00000000000-0", "0000000000;00", "00000000000!0", "00000000000:0", "0000 000000000", "0000\t000000000", "0000000000000\n"):
            m.time_codec.encode_iso = lambda text, g=glyph_marks: g
            for _ in range(2):
                with self.assertRaises(m.LineFormRefused) as cm:
                    m._time_piece("2026-09-07T03:17:55+00:00")
                self.assertEqual(cm.exception.name, m.GLYPH_IN_TIME)
                self.assertEqual(cm.exception.listing, [glyph_marks])
        self.assertEqual(marks_of(m), {})

    def test_a_value_that_is_not_a_text_is_refused_on_every_call_with_the_codec_s_name_and_is_never_kept(self):
        m, calls, _ = counting_encode_load()
        for bad in (None, 5, 1.5, True, b"2026-09-07T03:17:55+00:00", [], ["2026-09-07T03:17:55+00:00"], {}, {"a": 1}, ("a",), set()):
            for _ in range(2):
                with self.assertRaises(m.LineFormRefused) as cm:
                    m._time_piece(bad)
                self.assertEqual(cm.exception.name, "time-not-a-text")
                self.assertEqual(cm.exception.listing, [bad])
            self.assertNotIsInstance(cm.exception, TypeError)
        self.assertEqual(len(calls), 22, "the codec is reached on each call for a value that is not a text")
        self.assertEqual(marks_of(m), {})

    def test_the_kept_count_after_an_encode_of_a_whole_copy_equals_its_distinct_time_texts_and_a_second_pass_asks_the_codec_nothing(self):
        m, calls, inner = counting_encode_load()
        rows = scratch_rows()
        table = m.names_to_ids(rows).supplemented(WHAT_IF)
        distinct = set(x for i in range(len(rows)) for x in times_of(i // 2))
        self.assertEqual(len(distinct), 414)
        self.assertEqual(marks_of(m), {})
        first_pass = None
        for expect in (False, True):
            lines = [m.encode_row(row, table, times_of(i // 2)) for i, row in enumerate(rows)]      # two rows share each time triple
            if not expect:
                first_pass = lines
                self.assertEqual(len(marks_of(m)), len(distinct))
                self.assertEqual(set(marks_of(m)), distinct)
                self.assertEqual(sorted(calls), sorted(distinct), "the codec is asked once for each distinct text over 828 uses")
                done = len(calls)
            else:
                self.assertEqual(lines, first_pass, "the second pass writes the same lines")
        self.assertEqual(len(calls), done, "the second pass over the whole copy asks the codec nothing")
        self.assertEqual(len(marks_of(m)), len(distinct))
        for text, marks in marks_of(m).items():
            self.assertEqual(marks, inner(text))
        for i, line in enumerate(first_pass):
            self.assertEqual(m.decode_line(line, table)[1], times_of(i // 2))

    def test_two_loads_of_the_tool_keep_their_own_marks(self):
        a, calls_a, _ = counting_encode_load()
        b, calls_b, _ = counting_encode_load()
        t = times_of(3)
        a._time_piece(t[0])
        self.assertEqual(len(marks_of(a)), 1)
        self.assertEqual(marks_of(b), {})
        b._time_piece(t[0])
        self.assertEqual(calls_b, [t[0]])
        self.assertEqual(calls_a, [t[0]])

    def test_plant_a_key_of_the_first_ten_characters_gives_the_marks_of_another_text_where_texts_share_them(self):
        """The live source with the kept marks keyed by the first ten characters of a text: the crafted texts of two rows share those ten characters, so the plant gives the first row's marks to the second."""
        def marks_back(m):
            table, use = crafted_table(m)
            for t in (times_of(0), times_of(1)):
                assert m.decode_line(m.encode_row(use[0], table, t), table)[1] == t
        src = read(TOOL).decode("utf-8")
        pairs = (("kept = _TIME_MARKS.get(text) if", "kept = _TIME_MARKS.get(text[:10]) if"), ("_TIME_MARKS[text] = marks", "_TIME_MARKS[text[:10]] = marks"))
        for old, new in pairs:
            self.assertEqual(src.count(old), 1, old)
            src = src.replace(old, new)
        self.assertEqual((len(set(times_of(0) + times_of(1))), len(set(x[:10] for x in times_of(0) + times_of(1)))), (6, 1))
        marks_back(REAL)
        d = tempfile.mkdtemp(prefix="awigos-s5-plant-marks-")
        try:
            shutil.copyfile(CODEC, os.path.join(d, "time_codec.py"))
            path = os.path.join(d, "line_form_plant_marks.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write(src)
            plant = load(path, "line_form_plant_marks")
        finally:
            shutil.rmtree(d, ignore_errors=True)
        with self.assertRaises(AssertionError):
            marks_back(plant)


class TestPlants(unittest.TestCase):
    """Each plant is the live source with one term changed; the check named for it must red, and the same check must hold on the real tool."""

    def _plant(self, n):
        fn = dict(CHECKS)[PLANT_REDS[n]]
        self.assertIsNone(run_check(fn, REAL), "the check holds on the real tool")
        m = plant_module(n)
        red = run_check(fn, m)
        self.assertIsNotNone(red, "plant %d (%s) did not red check %s" % (n, PLANT_NAMES[n], PLANT_REDS[n]))

    def test_plant_1_the_count_from_0_reds_the_names_check(self):
        self._plant(1)

    def test_plant_2_a_tab_on_a_row_with_no_payload_reds_the_tab_check(self):
        self._plant(2)

    def test_plant_3_a_time_written_by_hand_reds_the_round_trip_check(self):
        self._plant(3)

    def test_plant_4_a_glyph_unescaped_in_a_name_reds_the_glyph_check(self):
        self._plant(4)


READERS_OF_AN_ID = tuple(os.path.join(REPO, "tools", "constitution", f) for f in ("born_in_candidate.py", "declared_in_record.py", "reader.py", "row_check.py"))


class TestTheFamiliesOfAnIdAreDefinedOnce(unittest.TestCase):
    """TF1 part A1: the written form's module defines the families of an id (z. and t.) once; the writer keeps z.; the number an id names is read the same in either family; a stranger family is refused."""

    def number_of(self, digits):
        n = 0
        for c in digits:
            n = n * 62 + ORACLE_ALPHABET.index(c)
        return n

    def test_the_families_are_z_and_t_and_the_writer_keeps_z(self):
        self.assertEqual(REAL.ID_FAMILIES, ("z.", "t."))
        self.assertEqual(REAL.ID_FAMILY, "z.")
        self.assertIn(REAL.ID_FAMILY, REAL.ID_FAMILIES)
        self.assertEqual([REAL.id_text(p) for p in (1, 61, 62, 3844)], [oracle_id(p) for p in (1, 61, 62, 3844)])
        self.assertTrue(all(REAL.id_text(p).startswith("z.") for p in range(1, 200)))      # no t id is written

    def test_parse_family_gives_the_family_and_the_number_and_parse_id_stays_a_number(self):
        for digits in ("1", "Z", "10", "3V", "4o8", "zE"):
            want = self.number_of(digits)
            for fam in ("z.", "t."):
                self.assertEqual(REAL.parse_family(fam + digits), (fam, want), fam + digits)
                got = REAL.parse_id(fam + digits)
                self.assertIs(type(got), int)
                self.assertEqual(got, want, fam + digits)
        self.assertEqual(REAL.parse_id("t.3V"), REAL.parse_id("z.3V"))

    def test_a_family_that_is_not_z_or_t_is_refused_by_name_by_both_readers(self):
        for bad in ("q.5", "y.5", "Z.5", "T.5", "tt.5", "t5", "z5", "t.", "t.0", "t.01", "t.5_", "t.5 ", " t.5", "t.-1", "5", "", "x", None, 5, b"t.5"):
            for fn in (REAL.parse_id, REAL.parse_family):
                with self.assertRaises(REAL.LineFormRefused, msg=repr(bad)) as cm:
                    fn(bad)
                self.assertEqual(cm.exception.name, "bad-id", repr(bad))

    def test_the_one_pattern_takes_each_family_and_no_stranger(self):
        pat = re.compile(REAL.ID_PATTERN)
        for ok in ("z.1", "t.1", "z.3V", "t.4o8", "t.zE"):
            self.assertIsNotNone(pat.fullmatch(ok), ok)
        for bad in ("q.1", "y.3V", "t.", "z.", "t_1", "tz.1", "T.1", "t.1-2"):
            self.assertIsNone(pat.fullmatch(bad), bad)
        self.assertEqual(pat.findall("a z.1 b t.2c q.3 -t.4 object.GRANT x.t.5 wt.6 (z.7)"), ["z.1", "t.2c", "t.4", "z.7"])      # not inside a longer word or after a dot

    def test_the_readers_of_an_id_in_the_constitution_type_no_family_of_their_own(self):
        for path in READERS_OF_AN_ID:
            src = read(path).decode("utf-8")
            self.assertIsNone(re.search(r"\bz\\\.|\bt\\\.|\[0-9A-Za-z\]\+", src), os.path.basename(path))       # no typed pattern of an id
            self.assertNotRegex(src, r"startswith\(\s*(lf|line_form|LF)\.ID_FAMILY\s*\)", os.path.basename(path))       # no reading of one family only
            self.assertNotIn("'z.'", src, os.path.basename(path))
            self.assertNotIn('"z."', src, os.path.basename(path))


class TestTheFamilyOfAnIdIsCarriedByTheWriterAndTheNamesTable(unittest.TestCase):
    """TF1 part B1: the writer of an id takes a family and refuses a stranger; the names table carries a family for a name (an optional fifth argument) and writes it in id_of, to_tsv and a row piece;
    a table with no family writes today's bytes; the size report counts an id of either family and no word that ends in t."""

    def test_the_writer_takes_a_family_and_refuses_a_stranger(self):
        self.assertEqual(REAL.id_text(5, "t."), "t.5")
        self.assertEqual(REAL.id_text(5, "z."), "z.5")
        self.assertEqual(REAL.id_text(5), "z.5")
        self.assertEqual([REAL.id_text(p, "t.") for p in (1, 61, 62, 3844)], ["t." + oracle_id(p)[2:] for p in (1, 61, 62, 3844)])
        for bad in ("q.", "y.", "Z.", "T.", "t", "z", "", "tt.", "t.5", None, 5, b"t."):
            with self.assertRaises(REAL.LineFormRefused, msg=repr(bad)) as cm:
                REAL.id_text(5, bad)
            self.assertEqual(cm.exception.name, "bad-id", repr(bad))

    def families_table(self, families):
        births, use = crafted_rows(REAL)
        base = REAL.names_to_ids(births + use)
        return REAL.NameTable(base.births, base.spellings, base.unborn, base.ambiguous, families), use

    def test_a_table_with_a_family_for_a_name_writes_it_in_its_three_writers(self):
        table, use = self.families_table({"alice": "t."})
        pos = table.births["alice"]
        self.assertEqual(table.id_of("alice"), "t." + oracle_id(pos)[2:])
        self.assertEqual(table.id_of("bob"), oracle_id(table.births["bob"]))
        rows = [ln.split("\t") for ln in table.to_tsv().splitlines()[1:]]
        by_name = dict((r[0], r[1]) for r in rows)
        self.assertEqual(by_name["alice"], "t." + oracle_id(pos)[2:])
        self.assertEqual(by_name["bob"], oracle_id(table.births["bob"]))
        line = REAL.encode_row(use[0], table, times_of(0))
        head = line.split(" ")
        self.assertEqual(head[2], "t." + oracle_id(pos)[2:])      # the object of the row: a row piece
        self.assertEqual(head[0], oracle_id(table.births["root"]))
        back, tb, _ = REAL.decode_line(line, table)
        self.assertTrue(same_row(back, use[0]))

    def test_a_table_with_no_family_writes_todays_bytes(self):
        births, use = crafted_rows(REAL)
        base = REAL.names_to_ids(births + use)
        empty = REAL.NameTable(base.births, base.spellings, base.unborn, base.ambiguous, {})
        for table in (base, empty, REAL.NameTable(base.births, base.spellings, base.unborn, base.ambiguous)):
            self.assertEqual(table.to_tsv(), base.to_tsv())
            for n, p in table.births.items():
                self.assertEqual(table.id_of(n), oracle_id(p))
            for i, row in enumerate(use):
                self.assertEqual(REAL.encode_row(row, table, times_of(i)), REAL.encode_row(row, base, times_of(i)))
        self.assertTrue(all(r.split("\t")[1].startswith("z.") for r in base.to_tsv().splitlines()[1:]))

    def test_supplemented_passes_the_family_map_on_and_a_family_outside_the_families_is_refused_at_the_writer(self):
        table, _use = self.families_table({"alice": "t."})
        more = table.supplemented({"newcomer": max(table.births.values()) + 1})
        self.assertEqual(more.id_of("alice"), table.id_of("alice"))
        self.assertEqual(more.id_of("newcomer"), "z." + oracle_id(more.births["newcomer"])[2:])
        bad, _use = self.families_table({"alice": "q."})
        with self.assertRaises(REAL.LineFormRefused) as cm:
            bad.id_of("alice")
        self.assertEqual(cm.exception.name, "bad-id")

    def test_the_size_report_counts_an_id_of_either_family_and_no_word_that_ends_in_t(self):
        def count(head):
            return REAL.size_report([], [head + "\n"])["id_pieces"]
        self.assertEqual(count("z.1 z.2 z.3 z.4 z.5"), 5)
        self.assertEqual(count("z.1 t.2 z.3 t.4 z.5"), 5)
        self.assertEqual(count("z.1 object.GRANT z.3 act.4 z.5"), 3)
        self.assertEqual(count("t.1 -t.2 x.t.3 wt.4 (t.5) z.6"), 4)      # t. is not counted inside a longer word or after a dot; z. stays unguarded as before
        self.assertEqual(count("object.GRANT"), 0)


if __name__ == "__main__":
    unittest.main()
