# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the stick's start: the SYSTEM's one act row through the one writer, before the prompt).
# HOST ONLY: scratch folders and in-process runs, no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PART-ST-1 - THE STICK'S START UNDER THE NEW CONSTITUTION: experiment/shell/start.py (run, members, set_digest), the one writer's SYSTEM entry (tools/constitution/one_writer.py write_system),
the shell's main (experiment/shell/shell.py: the start before the first line, a refusal ends it before the prompt) and the stick's tree list (tools/probe/make-stick.sh).
(plan sha256 e19740e9a3e9d800e551ae15fb6548a3af0f702e62e1db32396003288e79f96f; archi :12629, :12639, :12647, :12653; the reduced slice: ONE act row, the digest on the screen and not in the record.)
Each check is a function that raises on a fault; each plant is the code or the source made faulty, driven through the SAME check, which must turn red.
The binding read for tests/suite_classes.py is the start's module: experiment/shell/start.py.
Two checks run over the chain's copy of a session (the proof copy, a scratch folder that no repository file holds) when the environment names it: ST1_CHAIN_COPY=<folder with candidate-founding.lines and candidate-names.tsv>; they are skipped, by name, without it.
"""
import ast
import contextlib
import hashlib
import os
import re
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
os.environ.setdefault("AWIGOS_GUEST_BLOCKED", "1")
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "experiment", "shell"))
from tools.constitution import write_acts as wa, loop
from tools.constitution import one_writer as ow
import start
import shell

from tools.probe import stick_copy          # (BUILD 1B-2) the tree keeps no copy: the finder gives the made copy of the tree's seed
KEPT_COPY = stick_copy.copy_path()
START_PATH = os.path.join(REPO, "experiment", "shell", "start.py")
SHELL_PATH = os.path.join(REPO, "experiment", "shell", "shell.py")
STICK_SCRIPT = os.path.join(REPO, "tools", "probe", "make-stick.sh")
CHAIN_COPY = os.environ.get("ST1_CHAIN_COPY")
ALLOW = {"verdict": "ALLOW", "cite": "GRANT/attestation/system", "by": "membership", "at": 0, "detail": "not in force: none"}


@contextlib.contextmanager
def patched(obj, name, value):
    saved = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, saved)


_KEPT = []


def kept_record():
    if not _KEPT:
        _KEPT.append(wa.load(KEPT_COPY))
    return _KEPT[0]


def told(rec, actor="SYSTEM"):
    return {"actor": actor, "operation": start.OPERATION, "object": start.OBJECT, "target": start.OBJECT, "rows": [], "line": len(rec.lines) + 1, "form": None}


def source_of(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


@contextlib.contextmanager
def lawful_form():
    """the decider's form check made to pass for the kept copy (it holds no 'engine'): the entry's own logic is what the checks below read; the real decider runs in the two checks over the chain's copy"""
    with patched(loop, "read_form", lambda act, placed, at: None), patched(loop, "read_value", lambda act, placed, at: None):
        yield


def writer_with_engine(store_dir):
    """a writer over the kept copy in which 'engine' is born by the one writer's own birth write (the kept copy holds none; the chain's copy does): the entry's logic is read over it, the store attached after the birth"""
    w = ow.Writer(kept_record())
    try:
        w.write(start.OBJECT, "L21/CREATE-OP", now="2026-12-04T00:00:00+00:00")
    except ow.WriteRefused as e:          # (BUILD 1B-2) the found copy is the chain's own and already holds 'engine': nothing to birth; only the old kept copy needed this write
        if getattr(e, "check", None) != "second-birth":
            raise
    w.store = ow.Store(store_dir) if store_dir else None
    return w


class Shell1(object):
    """the smallest shell the start reads: a writer over the kept record with a store folder, and the shell's two answer methods"""

    def __init__(self, store, born=False):
        self.writer = writer_with_engine(store) if born else ow.Writer(kept_record(), ow.Store(store) if store else None)
        self.rec = self.writer.rec

    def answer(self, v):
        return ["REFUSED", "  cite:   %s" % v["cite"]]

    def after_lines(self, v):
        return []


# ---- the checks ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

def check_one_row_asked_once_stored(ask_calls=1):
    """A1 (i), in the entry's own logic: ONE row, by SYSTEM, with the cite, asked once, stored as one file that reads back equal, the record grown by that one row"""
    with tempfile.TemporaryDirectory() as d, lawful_form():
        w = writer_with_engine(d)
        n0, calls = len(w.rec.lines), []

        def ask(rec, t, at):
            for _ in range(ask_calls):
                calls.append(at)
            return dict(ALLOW, at=at)
        out = w.write_system(told(w.rec), ask)
        assert len(calls) == 1, "the act is asked %d times, once is the rule" % len(calls)
        assert out.verdict["verdict"] == "ALLOW" and out.refusal is None and out.store_refused is None
        assert len(out.made) == 1 and len(w.rec.lines) == n0 + 1, "the write makes one row"
        row = ow.line_form.decode_line(w.rec.lines[-1], w.rec.table)[0]
        assert (row["actor"], row["action"], row["object"], row["rule_cited"]) == ("SYSTEM", "attestation", "engine", "GRANT/attestation/system"), row
        assert row.get("target") is None and not any(isinstance(v, ow.line_form.Detailed) for v in row.values()), "the row holds no detail: the digest is not in the record"
        assert out.stored == ("w%d-%d.rows" % (n0 + 1, n0 + 1), 1)
        with open(os.path.join(d, out.stored[0]), "rb") as fh:
            assert fh.read() == "".join(out.made).encode("utf-8"), "the stored file reads back other bytes"


def check_refused_verdict_writes_nothing():
    with tempfile.TemporaryDirectory() as d, lawful_form():
        w = writer_with_engine(d)
        r0 = list(w.rows)
        out = w.write_system(told(w.rec), lambda rec, t, at: dict(ALLOW, verdict="REFUSE", cite="L4", at=at))
        assert out.made is None and w.rows == r0 and os.listdir(d) == [], "a refused act wrote"


def check_store_that_reads_back_other_is_taken_back():
    with tempfile.TemporaryDirectory() as d, lawful_form():
        w = writer_with_engine(d)

        def bad(self, first, lines):
            raise ow.StoreRefused(ow.READ_BACK_OTHER)
        r0 = list(w.rows)
        with patched(ow.Store, "put", bad):
            out = w.write_system(told(w.rec), lambda rec, t, at: dict(ALLOW, at=at))
        assert out.store_refused == ow.READ_BACK_OTHER and w.rows == r0 and out.made is None, "a write not stored whole stayed written"


def check_system_entry_takes_the_system_only():
    """[A4] in the entry: an act of any other actor is the writer's fault, nothing is asked"""
    with tempfile.TemporaryDirectory() as d, lawful_form():
        w = writer_with_engine(d)
        called, r0 = [], list(w.rows)
        try:
            w.write_system(told(w.rec, "owner"), lambda rec, t, at: called.append(at) or dict(ALLOW, at=at))
        except ow.WriterFault:
            assert not called and w.rows == r0
            return
        raise AssertionError("an act of the owner reached the SYSTEM's entry")


def check_no_typed_path_reaches_the_entry(texts):
    """[A4] by reading: no file of the shell but start.py (and shell.py by the import of start) names the SYSTEM's entry; the shell's typed acts go to write_create, write_end and write_put_back"""
    for name, text in texts.items():
        if name == "start.py":
            continue
        assert "write_system" not in text, "%s names the SYSTEM's entry" % name


def shell_texts():
    base = os.path.join(REPO, "experiment", "shell")
    return {n: source_of(os.path.join(base, n)) for n in sorted(os.listdir(base)) if n.endswith(".py") and (n.startswith("shell_") or n in ("shell.py", "writer.py", "start.py"))}


def check_members_and_digest_by_command(text):
    """A2: the members are read from sys.modules and hashed by command; the digest is the sha256 of the sorted '<path> TAB <sha256>' lines; no count and no file list is typed in start.py"""
    top = os.path.join(REPO, "tools", "refound")
    fake = {"a": types.SimpleNamespace(__file__=os.path.join(top, "line_form.py")), "b": types.SimpleNamespace(__file__=os.path.join(top, "time_codec.py")),
            "c": types.SimpleNamespace(__file__=os.path.join(REPO, "experiment", "shell", "shell.py")), "d": types.SimpleNamespace()}
    items = start.members(REPO, fake)
    assert [p for p, _d in items] == ["tools/refound/line_form.py", "tools/refound/time_codec.py"], items
    for p, dg in items:
        with open(os.path.join(REPO, p), "rb") as fh:
            assert dg == hashlib.sha256(fh.read()).hexdigest()
    again = "sha256:" + hashlib.sha256("".join("%s\t%s\n" % x for x in items).encode("utf-8")).hexdigest()
    assert start.set_digest(items) == again
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and ("/" in node.value or "constitution" in node.value) and ".py" in node.value:
            if len(node.value) < 80:
                raise AssertionError("a path typed in the start's code: %r" % node.value)
        if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool) and node.value not in (0, 1, 2, 3, 5, 8):
            raise AssertionError("a count typed in the start's code: %r" % node.value)


def check_start_line_says_not_recorded():
    """[C1]"""
    line = start.START_LINE % (1, 5, "sha256:" + "0" * 64, 3)          # (BUILD 1B-2) the line's four figures are the product's own: rows, line, digest, files
    assert "THIS DIGEST IS RECORDED" in line and "NOT YET RECORDED" not in line and "set_digest sha256:" in line


def check_main_runs_start_before_the_prompt_and_stops_on_a_refusal(text):
    """a refused start returns before the first screen and before the keys' sitting: read from main's tree"""
    main = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    src = ast.get_source_segment(text, main)
    at_start, at_screen, at_keys = src.index("start.run(sh)"), src.index("first_screen"), src.index("shell_keys.sit")
    assert at_start < at_keys and at_start < at_screen, "the start is not before the first line"
    handler = src[src.index("except start.StartRefused"):src.index("print(line)")]
    assert "return 1" in handler, "a refused start goes on to the prompt"


def check_list_names_what_the_shell_imports(text):
    """the stick's tree list names start.py, mr_live.py and mr_engine.py and every local module that a file of the list imports by its bare name (the failure of a tree that lacked mr_live)"""
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M)
    names = m.group(1).replace("\\\n", " ").split()
    for need in ("experiment/shell/start.py", "experiment/shell/mr_live.py", "experiment/shell/mr_engine.py"):
        assert need in names, "the list lacks %s" % need
        assert os.path.isfile(os.path.join(REPO, need))
    base = os.path.join(REPO, "experiment", "shell")
    listed = {n for n in names if n.startswith("experiment/shell/") and n.endswith(".py") and "*" not in n} | {"experiment/shell/" + f for f in os.listdir(base) if re.fullmatch(r"shell_.*\.py", f)}
    for rel in sorted(listed):
        for node in ast.walk(ast.parse(source_of(os.path.join(REPO, rel)))):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else []
            for mod in mods:
                top = mod.split(".")[0]
                if os.path.isfile(os.path.join(base, top + ".py")) and ("experiment/shell/" + top + ".py") not in listed:
                    raise AssertionError("%s imports %s, which the list does not name" % (rel, top))


def check_refused_start_stops_before_the_prompt():
    """(iii) a planted refusal: the kept copy holds no 'engine', so the real decider refuses the attestation by form; the start ends in StartRefused and writes nothing"""
    with tempfile.TemporaryDirectory() as d:
        sh = Shell1(d)
        try:
            start.run(sh)
        except start.StartRefused as e:
            assert any("refuses" in x for x in e.lines) and sh.writer.rows == [] and os.listdir(d) == []
            return
        raise AssertionError("a refused attestation did not stop the start")


def check_store_refusal_stops_the_start():
    with tempfile.TemporaryDirectory() as d, lawful_form():
        sh = Shell1(d, born=True)

        def bad(self, first, lines):
            raise ow.StoreRefused(ow.READ_BACK_OTHER)
        r0 = list(sh.writer.rows)
        with patched(wa, "ask", lambda rec, t, at: dict(ALLOW, at=at)), patched(ow.Store, "put", bad):
            try:
                start.run(sh)
            except start.StartRefused as e:
                assert sh.writer.rows == r0 and any("not stored whole" in x for x in e.lines)
                return
        raise AssertionError("a start whose row was not stored went on")


def check_no_store_stops_the_start():
    sh = Shell1(None)
    try:
        start.run(sh)
    except start.StartRefused:
        return
    raise AssertionError("a start with no store went on")


def check_no_write_activity_row(text):
    assert "WRITE-ACTIVITY" not in text and "write_activity" not in text.lower().replace("write-activity", "")


# ---- the tests -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

class TestStart(unittest.TestCase):
    def test_one_row_asked_once_stored(self):
        check_one_row_asked_once_stored()

    def test_refused_verdict_writes_nothing(self):
        check_refused_verdict_writes_nothing()

    def test_unstored_write_taken_back(self):
        check_store_that_reads_back_other_is_taken_back()

    def test_entry_takes_the_system_only(self):
        check_system_entry_takes_the_system_only()

    def test_no_typed_path_reaches_the_entry(self):
        check_no_typed_path_reaches_the_entry(shell_texts())

    def test_members_and_digest_by_command(self):
        check_members_and_digest_by_command(source_of(START_PATH))

    def test_start_line_says_not_recorded(self):
        check_start_line_says_not_recorded()

    def test_main_order(self):
        check_main_runs_start_before_the_prompt_and_stops_on_a_refusal(source_of(SHELL_PATH))

    def test_list_names_what_the_shell_imports(self):
        check_list_names_what_the_shell_imports(source_of(STICK_SCRIPT))

    @unittest.skip("RETIRED (BUILD 1B-2): its subject was the old kept copy itself (it held no 'engine', so the decider refused the attestation); the found copy is the chain's own and holds 'engine'. A refused start's stop stays covered by test_store_refusal_stops and test_no_store_stops.")
    def test_refused_start_stops(self):
        check_refused_start_stops_before_the_prompt()

    def test_store_refusal_stops(self):
        check_store_refusal_stops_the_start()

    def test_no_store_stops(self):
        check_no_store_stops_the_start()

    def test_no_write_activity_row(self):
        check_no_write_activity_row(source_of(START_PATH))

    @unittest.skipUnless(CHAIN_COPY, "ST1_CHAIN_COPY names no chain copy")
    def test_over_the_chains_copy_one_row_allowed_then_a_typed_act(self):
        with tempfile.TemporaryDirectory() as d:
            sh = shell.Shell(CHAIN_COPY, d)
            lines0 = list(sh.rec.lines)
            line, digest, items = start.run(sh)
            self.assertEqual(sh.rec.lines[:len(lines0)], lines0)
            self.assertEqual(len(sh.rec.lines), len(lines0) + 1)
            self.assertEqual(digest, start.set_digest(start.members()))
            out = sh.handle("CREATE-OP st1-t st1-t")
            self.assertEqual(out[0], "ALLOWED")
            self.assertEqual(len(sh.rec.lines), len(lines0) + 3)
            self.assertEqual(sorted(os.listdir(d))[0], "w%d-%d.rows" % (len(lines0) + 1, len(lines0) + 1))

    @unittest.skipUnless(CHAIN_COPY, "ST1_CHAIN_COPY names no chain copy")
    def test_a_typed_attestation_line_never_reaches_the_entry(self):
        with tempfile.TemporaryDirectory() as d:
            sh = shell.Shell(CHAIN_COPY, d)

            def boom(*a, **k):
                raise AssertionError("a typed line reached the SYSTEM's entry")
            with patched(ow.Writer, "write_system", boom):
                shell.handled(sh, "attestation engine engine")
                shell.handled(sh, "attestation engine engine ?")
            self.assertEqual(sh.writer.rows, [])


class TestPlants(unittest.TestCase):
    """each plant is driven through the SAME check and must turn it red"""

    def red(self, fn, *a):
        with self.assertRaises((AssertionError, ow.WriterFault, start.StartRefused, OSError)):
            fn(*a)

    def test_act_asked_twice_reds(self):
        self.red(check_one_row_asked_once_stored, 2)

    def test_second_birth_of_the_rows_reds(self):
        real = ow.Writer.write_system_row

        def twice(self, *a, **k):
            real(self, *a, **k)
            return real(self, *a, **k)
        with patched(ow.Writer, "write_system_row", twice):
            self.red(check_one_row_asked_once_stored)

    def test_a_digest_in_the_row_reds(self):
        real = ow.encode_rows

        def detailed(rows, table, cite, times, actor=ow.OWNER):
            return real([dict(rows[0], target=ow.line_form.Detailed("engine", "z.2"))], table, cite, times, actor)
        with patched(ow, "encode_rows", detailed):
            self.red(check_one_row_asked_once_stored)

    def test_typed_file_list_or_count_reds(self):
        text = source_of(START_PATH)
        self.red(check_members_and_digest_by_command, text + '\nTYPED = ("tools/constitution/loop.py",)\n')
        self.red(check_members_and_digest_by_command, text + "\nCOUNT = 16\n")

    def test_the_owner_at_the_entry_reds(self):
        real = ow.Writer.write_system

        def lax(self, told_, ask, now=None):
            return real(self, dict(told_, actor="SYSTEM"), ask, now)
        with patched(ow.Writer, "write_system", lax):
            self.red(check_system_entry_takes_the_system_only)

    def test_a_typed_path_to_the_entry_reds(self):
        texts = shell_texts()
        texts["shell_act.py"] += "\n    self.writer.write_system(told, ASK)\n"
        self.red(check_no_typed_path_reaches_the_entry, texts)

    def test_prompt_after_a_refused_attestation_reds(self):
        text = source_of(SHELL_PATH).replace("            return 1\n        print(line)", "            pass\n        print(line)", 1)
        self.assertNotEqual(text, source_of(SHELL_PATH))
        self.red(check_main_runs_start_before_the_prompt_and_stops_on_a_refusal, text)

    def test_start_after_the_prompt_reds(self):
        text = source_of(SHELL_PATH)
        moved = text.replace("            line, _digest, _members = start.run(sh)", "            line, _digest, _members = '', '', []", 1).replace("    for out in sh.first_screen():", "    start.run(sh)\n    for out in sh.first_screen():", 1).replace("if sh.stamp is not None:", "if False:", 1)
        self.red(check_main_runs_start_before_the_prompt_and_stops_on_a_refusal, moved)

    def test_a_list_that_lacks_a_module_reds(self):
        text = source_of(STICK_SCRIPT).replace("experiment/shell/mr_live.py ", "", 1)
        self.red(check_list_names_what_the_shell_imports, text)

    def test_a_store_that_keeps_nothing_reds(self):
        with patched(ow.Store, "put", lambda self, first, lines: (self.name_of(first, len(lines)), len(lines))):
            self.red(check_one_row_asked_once_stored)

    def test_a_write_activity_row_reds(self):
        self.red(check_no_write_activity_row, source_of(START_PATH) + "\nX = 'WRITE-ACTIVITY'\n")

    def test_a_line_that_hides_the_truth_reds(self):
        with patched(start, "START_LINE", "start: recorded %d %d %s %d"):
            self.red(check_start_line_says_not_recorded)


if __name__ == "__main__":
    unittest.main()
