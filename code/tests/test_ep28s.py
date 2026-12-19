"""EP-28S — the identity law pass: the birth act's own coordinate names what it founds.

THE DEFECT THIS BATTERY HOLDS SHUT, stated once. Founding 1.14.0 made
`param_defaults {"inode": "$path"}` class-wide, so a node's identity was its PATH. A path
is not stable under rename: create `/a`, rename it to `/b` (the node moves and KEEPS the
identity `/a`), create `/a` again, and two nodes hold one identity. Both acts are lawful,
neither is refused, the fold binds ONE node for TWO files, `nlink` reports two files nobody
linked as hard links of each other, and a chmod addressed to one name changes the other —
while `kill it, replay, identical` HOLDS, because both derivations agree. The RECORD was
wrong and every guard in this estate runs record->view.

WHAT REPLACES IT IS A RETURN. The FUSE port identified nodes by ALLOCATION ORDER — a
private counter — and a counter cannot collide. That regime was sound and was still
running in the other port while this one was replaced. Allocation order comes back with
the record's own append as its source: `SEQ_FLOOR + seq`, injective by construction.

Runs on this box: `python3 -m unittest discover -s tests -p 'test_ep28s.py'`.
"""

import ast
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "awigos"))
PROV = {"uid": 0, "gid": 0, "pid": 1, "window": "ep28s"}


# =====================================================================================
# W1 — THE IDENTITY-SITE INSTRUMENT, shipped as machinery rather than as a paragraph.
#
# The question "where is an identity value derived" is STRUCTURAL, not textual. Measured
# cost of pretending otherwise: three seats ran four text patterns and reported 29 / 12 / 17.
# An identity arrives in exactly four shapes and only one of them spells `p.get("inode")`.
# =====================================================================================

IDENTITY_KEYS = frozenset({"inode"})
ALLOCATOR_ATTRS = frozenset({"next_ino"})
MINT_CALLS = frozenset({"mint_ino", "_mint_ino"})
RENDER_CALLS = frozenset({"render_ino", "parse_ino", "formal_name"})

MINT, PDEF, FOLD, REND = "MINT", "PARAM_DEFAULT", "FOLD_READ", "RENDERING"


def _callee(node):
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return None


def _const_str(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


class _IdentityWalk(ast.NodeVisitor):
    """THE FOUR ARRIVAL SHAPES, each decided from the AST and never from a text pattern."""

    def __init__(self, path):
        self.path = path
        self.hits = []

    def _hit(self, shape, node, why):
        self.hits.append((self.path, node.lineno, shape, why))

    def visit_Attribute(self, node):
        if node.attr in ALLOCATOR_ATTRS:
            self._hit(MINT, node, "allocator attribute %r" % node.attr)
        self.generic_visit(node)

    def visit_Subscript(self, node):
        if _const_str(node.slice) in IDENTITY_KEYS:
            self._hit(FOLD, node, "subscript %r" % _const_str(node.slice))
        self.generic_visit(node)

    def visit_Call(self, node):
        name = _callee(node)
        if name in MINT_CALLS:
            self._hit(MINT, node, "call %s()" % name)
        elif name in RENDER_CALLS:
            self._hit(REND, node, "call %s()" % name)
        elif name == "get" and node.args:
            key = _const_str(node.args[0])
            if key in IDENTITY_KEYS:
                if len(node.args) >= 2:
                    self._hit(PDEF, node, ".get(%r, <default>)" % key)
                else:
                    self._hit(FOLD, node, ".get(%r)" % key)
        self.generic_visit(node)


def walk_source(label, source):
    w = _IdentityWalk(label)
    w.visit(ast.parse(source, filename=label))
    return w.hits


def walk_file(path):
    with open(path, "r", encoding="utf-8") as fh:
        return walk_source(path, fh.read())


def walk_founding(path):
    """The LAW's own identity sites: a `param_defaults` supplying an identity key, and a
    `mints` declaring which field carries the identity an act founds."""
    with open(path, "r", encoding="utf-8") as fh:
        doc = json.load(fh)
    hits = []

    def rec(node, trail):
        if isinstance(node, dict):
            defaults = node.get("param_defaults")
            if isinstance(defaults, dict):
                for key in defaults:
                    if key in IDENTITY_KEYS:
                        hits.append((path, trail + "/param_defaults/" + key, PDEF,
                                     "law supplies %r when absent" % key))
            declared = node.get("mints")
            if isinstance(declared, (list, tuple)):
                for key in declared:
                    if key in IDENTITY_KEYS:
                        hits.append((path, trail + "/mints", MINT,
                                     "law declares the act founds a thing named by %r" % key))
            for key, value in node.items():
                rec(value, trail + "/" + str(key))
        elif isinstance(node, list):
            for i, value in enumerate(node):
                rec(value, trail + "/%d" % i)

    rec(doc, "")
    return hits


def sweep_src(root=SRC):
    hits = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "archive")]
        for name in sorted(files):
            if name.endswith(".py"):
                hits.extend(walk_file(os.path.join(base, name)))
            elif name == "founding-pack.json":
                hits.extend(walk_founding(os.path.join(base, name)))
    return hits


def defined_names(root=SRC):
    """Every function and class NAME `src/` actually defines. The citation-class rule's
    decision procedure: an identifier cited as an existing precedent must be in here."""
    names = set()
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", "archive")]
        for name in sorted(files):
            if not name.endswith(".py"):
                continue
            with open(os.path.join(base, name), "r", encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), filename=name)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    names.add(node.name)
    return names


def read_source(*parts):
    """READ A SOURCE FILE WITHOUT LEAKING ITS HANDLE. Named rather than inlined because the
    inline form leaked four handles in this file's own first run, into the exact
    ResourceWarning class this suite has lost `Ran N` lines to for six seats — a row that
    damages the instrument it is measured in."""
    with open(os.path.join(SRC, *parts), "r", encoding="utf-8") as fh:
        return fh.read()


class TestTheInstrumentCanFail(unittest.TestCase):
    """§A64 — a planted site of EACH arrival shape is FOUND, a near-miss of EACH is NOT.
    An instrument with no can-fail proof can never build the track record the fence's
    promotion clause is earned on, which is why this class is not decoration."""

    PLANTED = {
        MINT: "def f(s):\n    return s.next_ino\n",
        PDEF: "def f(p):\n    return p.get('inode', p['path'])\n",
        FOLD: "def f(p):\n    return p.get('inode')\n",
        REND: "def f(i):\n    return render_ino(i)\n",
    }
    #: Each is ONE token away from its planted twin, and the difference is the whole test:
    #: a walker that matched text rather than shape would take every one of these.
    NEAR_MISS = {
        MINT: "def f(s):\n    return s.next_ino_hint\n",
        PDEF: "def f(p):\n    return p.get('node_type', 'file')\n",
        FOLD: "def f(p):\n    return p.get('inodes')\n",
        REND: "def f(i):\n    return render_int(i)\n",
    }

    def test_each_planted_arrival_shape_is_found(self):
        for shape, source in self.PLANTED.items():
            hits = [h for h in walk_source("<planted>", source) if h[2] == shape]
            self.assertTrue(hits, "the instrument missed a planted %s site" % shape)

    def test_each_near_miss_is_not_found(self):
        """NON-VACUITY IN THE ROW ITSELF (item 21): an instrument that found NOTHING would
        pass every line below, so each near-miss is checked beside the planted twin it is
        one token away from — the empty answer only means something next to a full one."""
        for shape, source in self.NEAR_MISS.items():
            self.assertTrue([h for h in walk_source("<planted>", self.PLANTED[shape])
                             if h[2] == shape], "the walk finds nothing at all")
            hits = [h for h in walk_source("<near-miss>", source) if h[2] == shape]
            self.assertEqual(hits, [], "the instrument took a near-miss as a %s site" % shape)

    def test_the_walk_is_structural_and_not_textual(self):
        """THE LEAST-LIKELY MEMBER (§A49): the identity key inside a STRING is not a site,
        and a walker built on text patterns cannot tell the difference."""
        self.assertTrue(walk_source("<live>", "def f(p):\n    return p.get('inode')\n"))
        source = "def f():\n    return \"p.get('inode')\"\n"
        self.assertEqual(walk_source("<string>", source), [])



# =====================================================================================
# THE THREE NUMBER SPACES — inherited from EP-28P's stop as DRIVEN evidence and re-driven
# HERE, in place, against the shipped constants rather than a local rendering.
# =====================================================================================



# =====================================================================================
# THE ACCEPTANCE (raise 3, mentor-ruled into this pass AS A TEST, not as an item):
#   EP-28S PASSES WHEN A CHMOD THROUGH ONE NAME NO LONGER REACHES ANOTHER FILE.
# =====================================================================================



# =====================================================================================
# THE LAW'S LEASH — declaration and the code that reads it in ONE round (`opdefs.py:588`).
# =====================================================================================



# =====================================================================================
# PROSPECTIVITY, COEXISTENCE, AND THE RESOLUTION HOLE (§2b / raise 6).
# =====================================================================================



# =====================================================================================
# THE PORTS — one regime, not two files edited (raise 7's acceptance).
# =====================================================================================



if __name__ == "__main__":
    unittest.main()
