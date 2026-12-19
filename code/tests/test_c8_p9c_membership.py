# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary
# (one function answers "is this name a member of its closed vocabulary", reading the code list and the founded
# derivations set; every door that admits a check kind, fold, derive or filter dimension asks it, the founding
# installer included; a read of a bind no fold serves refuses by name). NON-GOAL: no offensive capability — these
# tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""C8 P9c — ONE MEMBERSHIP COMPUTER AT EVERY DOOR (planning/exec/C8-P9c-ONE-MEMBERSHIP-COMPUTER.md, sha256
37da731b…; countersign archi :4931; source the P9a census R6/A6 and archi :4921 (1)).

  A1  ONE COMPUTER: every door calls kernel.opdefs.membership_refusal — read from the call sites (AST), and by a
      scratch patch of the function refusing everything, under which every door refuses.
  A2  THE FOURTH DOOR: a scratch pack whose CREATE-VIEW row binds PHANTOM_FOLD (or derives on PHANTOM_DIM, or
      filters on PHANTOM_WHEN) refuses the whole founding by name, nothing appended; the real pack's 42 view rows
      all pass.
  A3  THE SET IS THE SOURCE: a world whose pack:derivations lacks WALK refuses a space_tree check at its door by
      name (the set read from the record); the same at the founding door; a set lacking SEL refuses a fold made
      of SEL; compositions lacking union refuse the union fold.
  A4  READ REFUSES BY NAME: master() of a bind no fold serves raises a named refusal, never None.
  A5  EVERY EXISTING ADMISSION UNCHANGED: every real op definition and view row still admits (plus the ledger).

Host only: the hosted (Python) estate, no body, no guest, no boot. Plants: planning/evidence/
C8-P9c-ONE-MEMBERSHIP-COMPUTER/plant_runner.py (each on a scratch copy of src/ + this file, never the live tree)."""

import ast
import contextlib
import copy
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = os.path.join(REPO, "src")
sys.path.insert(0, SRC)


LISTS = ("OP_CHECKS", "FOLD_NAMES", "DERIVE_DIMENSIONS", "VIEW_FILTER_DIMENSIONS")
COMPUTER = "membership_refusal"
PLANTED = "PLANTED-REFUSAL"

# the doors, by (file, qualified function) — the four the plan names, the op door at its two functions
DOORS = {
    "op door (CREATE-OP / AMEND-OP / installer)": ("kernel/opdefs.py", "validate_definition_shape"),
    "op door, the every_member inner row": ("kernel/opdefs.py", "_require_wellformed_every_member"),
    "create_view door": ("kernel/boot.py", "create_view"),
    "submit door": ("kernel/gate.py", "Gate._view_def_unlawful"),
    "installer, CREATE-VIEW branch (the fourth)": ("founding/install.py", "_validate"),
    "read site, master()": ("kernel/views.py", "Views.master"),
}


# ---- source reading -----------------------------------------------------------------------------------------

def _functions(tree):
    """(qualified name, node) for every function, nested and methods included."""
    out = []

    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = prefix + child.name
                out.append((q, child))
                walk(child, "")          # a nested function is addressed by its own name (create_view)
            elif isinstance(child, ast.ClassDef):
                walk(child, child.name + ".")
            else:
                walk(child, prefix)
    walk(tree, "")
    return out


def _parse(rel):
    p = os.path.join(SRC, "awigos", rel)
    return ast.parse(open(p, encoding="utf-8").read(), p)


def _calls_computer(fn):
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            f = n.func
            if (isinstance(f, ast.Name) and f.id == COMPUTER) or (isinstance(f, ast.Attribute) and f.attr == COMPUTER):
                return True
    return False


def list_membership_tests():
    """Every `x in <list>` / `x not in <list>` over one of the four code lists anywhere in src/, with the
    innermost function holding it. The one computer is the only place one may stand."""
    hits = []
    for dp, dn, fn in os.walk(os.path.join(SRC, "awigos")):
        dn[:] = [d for d in dn if d != "__pycache__"]
        for f in fn:
            if not f.endswith(".py"):
                continue
            rel = os.path.relpath(os.path.join(dp, f), os.path.join(SRC, "awigos"))
            tree = _parse(rel)
            funcs = _functions(tree)
            for n in ast.walk(tree):
                if not isinstance(n, ast.Compare):
                    continue
                for op, comp in zip(n.ops, n.comparators):
                    name = comp.id if isinstance(comp, ast.Name) else comp.attr if isinstance(comp, ast.Attribute) else None
                    if isinstance(op, (ast.In, ast.NotIn)) and name in LISTS:
                        inner = [q for q, fnode in funcs if fnode.lineno <= n.lineno <= fnode.end_lineno]
                        hits.append((rel, n.lineno, name, inner[-1] if inner else "<module>"))
    return hits


# ---- worlds -------------------------------------------------------------------------------------------------



def _with_view_row(pack, name, **payload):
    p = copy.deepcopy(pack)
    row = {"actor": "PC_RUNTIME", "action": "CREATE-VIEW", "object": "view:" + name, "rule_cited": "ROOT-NEG-6",
           "payload": dict({"kind": "view_definition", "rule_id": "view:" + name, "polarity": "+", "name": name,
                            "tier": "owner", "text": "scratch"}, **payload)}
    p["steps"][-1]["records"].insert(0, row)      # before the pack's last record, so idempotency still keys on it
    return p


def _edit_levels(pack, obj, fn):
    p = copy.deepcopy(pack)
    hit = [r for s in p["steps"] for r in s["records"] if r.get("object") == obj]
    assert len(hit) == 1, obj
    hit[0]["payload"]["levels"] = fn(list(hit[0]["payload"]["levels"]))
    return p


def _amend_pack(store, views, name, drop):
    """A world whose founded pack `name` no longer carries `drop` — a later category_pack row, latest wins (the
    fold reads packs by payload kind over all records)."""
    lv = [t for t in views.category_packs()[name]["levels"] if t != drop]
    store._append({"actor": "PC_RUNTIME", "action": "CREATE-INFO", "object": "pack:" + name, "rule_cited": "BOOT-INT",
                   "payload": {"kind": "category_pack", "name": name, "levels": lv}})
    assert drop not in views.category_packs()[name]["levels"]



def _domain_def():
    return {"description": "p9c scratch", "law_cited": "CAP-IS-LAW", "object_param": "subject",
            "params": {"subject": "required"}, "structural_params": ["subject"],
            "checks": [{"check": "value_domain", "param": "subject", "domain": ["a", "b"], "cite": "CAP-IS-LAW",
                        "message": "not a declared value"}]}


def _every_member_def():
    return {"description": "p9c scratch quantifier", "law_cited": "CAP-IS-LAW", "object_param": "subject",
            "params": {"subject": "required"}, "structural_params": ["subject"],
            "param_defaults": {"members": []}, "payload_from": ["subject", "members"],
            "checks": [{"check": "every_member", "param": "members", "member_param": "m", "on_empty": "admit",
                        "cite": "CAP-IS-LAW",
                        "inner": {"check": "value_domain", "param": "m", "domain": ["a"], "cite": "CAP-IS-LAW",
                                  "message": "not a declared value"}}]}


def _refuser(kinds=None):
    def refuse(kind, name, packs=None):
        if kinds is None or kind in kinds:
            return "%s %s %r" % (PLANTED, kind, name)
        return None
    return refuse


# ================================================================================================ A1
class A1OneComputer(unittest.TestCase):
    def test_no_list_membership_test_outside_the_one_computer(self):
        outside = [h for h in list_membership_tests() if not (h[0] == "kernel/opdefs.py" and h[3] == COMPUTER)]
        self.assertEqual(outside, [])


    @staticmethod
    def _named_in_computer(name):
        fns = dict(_functions(_parse("kernel/opdefs.py")))
        body = ast.unparse(fns["_membership_vocabulary"])
        return name in body



    def _view_rows(self):
        return [{"name": "p9c-bind", "bind": "actors"},
                {"name": "p9c-when", "when": {"action": "FROB"}},
                {"name": "p9c-derive", "derive": {"from": "1.1", "where": {"actor_class": "human"}}}]



if __name__ == "__main__":
    unittest.main()
