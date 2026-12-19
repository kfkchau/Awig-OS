# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the comparison tool names the thing that a definition derives as the kept copy spells it, so the decider is asked the thing and not the template's spelling of it). HOST ONLY: the founding pack,
# the kept comparison tool and a scratch copy; no guest, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PLTF - A NAME THAT A DEFINITION DERIVES IS ASKED BY THE COPY'S OWN SPELLING: tools/constitution/sw6e_comparison.py (draft_things and copy_spelling). (plan sha256 4ae191629a6fc7d0191bc6efd556e5731d3f9a8a6fbb2799e5ddb592f9dc3e44; mgr :12167 (2); mtr :12172.)
HANDOVER's definition derives its object by the template 'system:root-authority'; the kept copy holds that thing as 'root-authority'. The comparison tool gave the template's spelling, so the decider refused every HANDOVER by form before any rule. The tool now gives each drafted name (object and target)
as the copy spells it, by born_in_candidate._spelled with born_in_candidate.prefix_kept over the copy (CALLED, never copied); a name the copy keeps whole ('system:clock') stays whole; a name the copy holds as written, or whose spelling the copy does not hold, is asked as it was.
Each check is a function that asserts; each plant is a change that the same check must refuse. The binding read for tests/suite_classes.py is the comparison tool's path: tools/constitution/sw6e_comparison.py; its suite line and typed-figures row are the manager's at the close."""
import ast
import os
import re
import shutil
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
from tools.constitution import sw6e_comparison as C
from tools.constitution import scenarios as sc
from tools.constitution import born_in_candidate as bic

TOOL = os.path.join(REPO, "tools", "constitution", "sw6e_comparison.py")
# a scratch copy: one birth by CREATE-INFO each, except the operations (CREATE-OP). 'system:clock' and 'system:succession' stand beside 'clock' and 'succession' (one other birth, the same act): the copy keeps their prefix. 'system:root-authority' has no other birth of the bare
# word: the copy holds it as 'root-authority'. 'MEM-GRANT' is held bare (the pack's template names it 'op:MEM-GRANT'); nothing here holds 's1' or 'space:s1'.
NAMES = [("z.1", "CREATE-INFO"), ("z.2", "CREATE-OP"), ("z.3", "system:clock"), ("z.4", "clock"), ("z.5", "op:MEM-GRANT"), ("z.6", "system:root-authority"), ("z.7", "system:succession"), ("z.8", "succession")]
ACT_OF = {"z.5": "z.2"}
_DEFS = {}


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def function_source(src, name):
    start = src.index("def %s(" % name)
    end = src.find("\ndef ", start + 1)
    return src[start:end if end > 0 else len(src)]


def scratch_copy():
    """-> (the stub the tool reads as S['copy'], its folder): the copy's lines and names files (candidate-founding.lines, candidate-names.tsv) and its names table, as the scenario tool reads them."""
    d = tempfile.mkdtemp(prefix="ltf-copy-")
    lines = []
    for k, (i, _n) in enumerate(NAMES, 1):
        lines.append("z.0 %s %s _ z.0 t t t\n" % (ACT_OF.get(i, "z.1"), i))
    with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(ln.rstrip("\n") + "\t0\n" for ln in lines))
    with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("".join("%s\t%s\n" % (i, n) for i, n in NAMES))
    rl, names = sc.read_copy(d)
    return types.SimpleNamespace(dir=d, lines=rl, table=sc.copy_table(names)), d


class Held(unittest.TestCase):
    """The tool's state over the pack's definitions and the scratch copy; restored after each test."""

    def setUp(self):
        C._load()
        self.saved = dict((k, C.S[k]) for k in ("defs", "classes", "copy", "keep") if k in C.S)
        self.copy, self.dir = scratch_copy()
        if not _DEFS:
            _DEFS.update(C.definitions())
        C.S["defs"] = _DEFS
        C.S["classes"] = {"object": (), "target": ()}
        C.S.pop("keep", None)
        C.S["copy"] = self.copy

    def tearDown(self):
        for k in ("defs", "classes", "copy", "keep"):
            C.S.pop(k, None)
        C.S.update(self.saved)
        shutil.rmtree(self.dir, ignore_errors=True)


def check_the_copys_spelling():
    """The one acceptance, as a function: each drafted name is asked as the copy spells it."""
    births = C.S["copy"].table.births
    assert "root-authority" in births and "system:root-authority" not in births, "the scratch copy holds the thing as the copy writes it"
    assert C.draft_things("HANDOVER", {}) == ("root-authority", "root-authority", ""), "the template's 'system:root-authority' is asked as the copy spells it: %r" % (C.draft_things("HANDOVER", {}),)
    assert C.draft_things("TICK", {}) == ("system:clock", "system:clock", ""), "a name the copy keeps whole stays whole: %r" % (C.draft_things("TICK", {}),)
    assert C.draft_things("ACCEPT-SUCCESSION", {})[:2] == ("system:succession", "system:succession"), "a second name kept whole"
    assert C.draft_things("OBSERVE-RESOURCE", {"object": "op:MEM-GRANT", "event": "x"})[:2] == ("MEM-GRANT", "MEM-GRANT"), "a name given with a kind prefix is asked as the copy holds the thing: %r" % (C.draft_things("OBSERVE-RESOURCE", {"object": "op:MEM-GRANT", "event": "x"}),)
    assert C.draft_things("OBSERVE-RESOURCE", {"object": "MEM-GRANT", "event": "x"})[:2] == ("MEM-GRANT", "MEM-GRANT"), "a name already as the copy holds it is asked as it is"
    assert C.draft_things("CREATE-SPACE", {"name": "s1"}) == ("space:s1", "space:s1", ""), "a name whose spelling the copy does not hold is asked as it was"
    assert C.draft_things("MEM-GRANT", {"region": "r9", "size": 4})[:2] == ("r9", "r9"), "a name with no kind prefix is asked as it was"
    assert C.draft_things("OBSERVE-RESOURCE", {"object": "op:NOT-HELD", "event": "x"})[:2] == ("op:NOT-HELD", "op:NOT-HELD"), "a name whose spelling the copy does not hold is asked as it was"


class TestTheDerivedNameIsAskedByTheCopysSpelling(Held):
    def test_the_derived_name_is_spelled_as_the_copy_spells_the_thing(self):
        check_the_copys_spelling()

    def test_the_scratch_copy_is_read_by_the_copys_own_rule(self):
        keep = bic.prefix_kept(self.copy.lines, sc.read_copy(self.dir)[1])
        self.assertEqual(keep, {"system:clock", "system:succession"})
        self.assertIn("root-authority", C.S["copy"].table.births, "the copy holds the thing as it writes it")
        C.draft_things("HANDOVER", {})
        self.assertEqual(C.S["keep"], keep, "the set the tool holds is the copy's own prefix_kept, computed from the copy")

    def test_the_target_is_spelled_as_the_object_is(self):
        o, t, why = C.draft_things("HANDOVER", {})
        self.assertEqual((o, t, why), ("root-authority", "root-authority", ""))
        o, t, why = C.draft_things("COMMS-SEND", {"to": "system:root-authority", "channel": "c", "entity": "e"})
        self.assertEqual(t, "root-authority", "a target that a definition takes from an input is spelled the same way")

    def test_with_no_copy_loaded_the_name_is_as_the_template_gives_it(self):
        C.S.pop("copy")
        self.assertEqual(C.draft_things("HANDOVER", {}), ("system:root-authority", "system:root-authority", ""))
        self.assertEqual(C.copy_spelling("system:root-authority"), "system:root-authority")

    def test_a_name_that_is_not_a_name_is_returned_as_it_is(self):
        self.assertEqual(C.copy_spelling(None), None)
        self.assertEqual(C.copy_spelling(""), "")
        self.assertEqual(C.draft_things("MEM-GRANT", {}), (None, None, ""), "a missing coordinate stays a missing coordinate")

    def test_the_tool_holds_the_one_rule_and_no_typed_name(self):
        src = read(TOOL)
        body = function_source(src, "copy_spelling") + function_source(src, "draft_things")
        self.assertIn("bic._spelled(", body)
        self.assertIn("bic.prefix_kept(", body)
        self.assertEqual(second_rule(body), [], "no second spelling rule beside born_in_candidate's")
        self.assertEqual(typed_names(body), [], "no list of names typed in the tool")


def second_rule(body):
    """The lines of the tool's spelling code that cut a kind prefix by themselves: a walk over the kind prefixes, or a slice past a prefix's length. Empty for a tool that calls the copy's rule."""
    return [ln for ln in body.split("\n") if re.search(r"KIND_PREFIXES|\.startswith\(\s*p\b|\[\s*len\(\s*p\s*\)\s*:|partition\(\s*[\"']:[\"']\s*\)|split\(\s*[\"']:[\"']", ln) and not ln.lstrip().startswith("#")]


def typed_names(body):
    """The string constants of the tool's spelling code (docstrings left out) that the pack's derived names or the kind prefixes spell: 'system:...', 'root-authority', 'clock', 'succession', 'op:...', 'view:...', 'space:...'."""
    out = []
    for fn in ast.parse(body).body:
        for node in ast.walk(fn):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node is not (fn.body[0].value if fn.body and isinstance(fn.body[0], ast.Expr) else None):
                if re.fullmatch(r"(?:system:[\w-]+|root-authority|clock|succession|op:[\w-]+|view:[\w-]+|space:[\w-]+)", node.value):
                    out.append(node.value)
    return out


class TestPlants(Held):
    """Each plant is a change that the one check must refuse (it raises AssertionError): the check can fail."""

    def test_the_unplanted_check_passes(self):
        check_the_copys_spelling()

    def test_plant_a_drafted_name_is_asked_with_its_prefix_where_the_copy_drops_it(self):
        saved = C.copy_spelling
        C.copy_spelling = lambda name: name
        try:
            with self.assertRaises(AssertionError) as cm:
                check_the_copys_spelling()
        finally:
            C.copy_spelling = saved
        self.assertIn("system:root-authority", str(cm.exception))

    def test_plant_a_name_the_copy_keeps_whole_is_spelled_bare(self):
        saved = C.bic.prefix_kept
        C.bic.prefix_kept = lambda lines, names: set()
        C.S.pop("keep", None)
        try:
            with self.assertRaises(AssertionError) as cm:
                check_the_copys_spelling()
        finally:
            C.bic.prefix_kept = saved
            C.S.pop("keep", None)
        self.assertIn("keeps whole", str(cm.exception))

    def test_plant_a_name_whose_spelling_the_copy_does_not_hold_is_spelled_bare(self):
        saved = C.copy_spelling

        def always(name):
            c = C.S["copy"]
            if "keep" not in C.S:
                C.S["keep"] = bic.prefix_kept(c.lines, sc.read_copy(c.dir)[1])
            return bic._spelled(name, C.S["keep"])
        C.copy_spelling = always
        try:
            with self.assertRaises(AssertionError) as cm:
                check_the_copys_spelling()
        finally:
            C.copy_spelling = saved
        self.assertIn("as it was", str(cm.exception))

    def test_plant_a_second_spelling_rule_written_in_the_tool_is_found(self):
        src = read(TOOL)
        body = function_source(src, "copy_spelling") + function_source(src, "draft_things")
        self.assertEqual(second_rule(body), [])
        planted = body.replace("    spelled = bic._spelled(name, S[\"keep\"])", "    spelled = name\n    for p in bic.lf.KIND_PREFIXES:\n        if name.startswith(p):\n            spelled = name[len(p):]")
        self.assertNotEqual(planted, body)
        self.assertNotEqual(second_rule(planted), [], "a rule beside born_in_candidate's is found")

    def test_plant_a_list_of_names_typed_in_the_tool_is_found(self):
        src = read(TOOL)
        body = function_source(src, "copy_spelling") + function_source(src, "draft_things")
        self.assertEqual(typed_names(body), [])
        planted = body.replace("    c = S.get(\"copy\")", "    if name == 'system:root-authority':\n        return 'root-authority'\n    c = S.get(\"copy\")")
        self.assertNotEqual(planted, body)
        self.assertNotEqual(typed_names(planted), [])
        planted2 = body.replace("    c = S.get(\"copy\")", "    SPELLED = {\"system:root-authority\": \"root-authority\"}\n    c = S.get(\"copy\")")
        self.assertNotEqual(typed_names(planted2), [])

    def test_plant_the_one_call_of_the_rule_is_dropped_from_the_draft(self):
        body = function_source(read(TOOL), "draft_things")
        self.assertTrue(draft_asks_the_spelled_name(body))
        self.assertFalse(draft_asks_the_spelled_name(body.replace("copy_spelling(o), copy_spelling(t)", "o, t")), "a draft that returns the template's own names is found")
        self.assertFalse(draft_asks_the_spelled_name(body.replace("copy_spelling(t)", "t")), "a target left as the template gives it is found")


def draft_asks_the_spelled_name(body):
    """True when the draft returns both of its names through the one function that spells them."""
    return bool(re.search(r"return copy_spelling\(o\), copy_spelling\(t\), \"\"", body))


if __name__ == "__main__":
    unittest.main()
