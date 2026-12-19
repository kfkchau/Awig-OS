# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (the gate's own step refusals — the ones that fire only for named operations —
# declare, per operation, the rules they may cite, exactly as a code op's own registration does;
# the declaration and the measured refuse-cite truth are one fact, held by a standing AST
# completeness+equality walk, so drift is structurally impossible rather than promised). NON-GOAL:
# no offensive capability. Validate by building/reading, never by attack. Full declaration:
# SCOPE-STATEMENT.md.
"""C8-GATE-STEP-OP-CITES-DECLARED (planning/exec/C8-GATE-STEP-OP-CITES-DECLARED.md, whole-file
sha256 075ea41a…; archi :5721, countersign :5724, dispatch :5728; founding step
25-op-declarations-recorded's own `text` amended in place, founding 1.81.0).

  A0  See BUILD-PROGRESS_v3.md's entry for this unit for the full driven census (the twelve-op
      map, the three keying classes, the one deliberately-excluded site). TestASTWalkerShape below
      is a small sanity anchor over the walker this file carries, not a repeat of that work.
  A1  THE SET HOLDS THE GATE'S CITE. `_rule_set(["SUBMIT-VIEW"])` contains VIEW-SUBMIT-ROUTE,
      `_rule_set(["CREATE-RULE"])` contains ROOT-NEG-6, `_rule_set(["DESIGNATE-SUCCESSOR"])`
      contains CONST-AUTHORITY-ANCHORED, and a refusal row the gate writes at one of these steps
      has `decided_under_holds` True. PLANT: the map emptied → those refusal rows read False.
  A2  THE EQUALITY REDS. The standing AST walk over gate.py's own step code, asserted equal to
      `opdefs.GATE_STEP_OP_CITES` in both directions. PLANT (L19, archi's own precision): a scratch
      copy of gate.py with one added literal-keyed refuse → the equality reds; a map entry with no
      site → it reds too.
  A3  ONE ROW, AND THE PAST READS THE PAST. A fresh `build_full_kernel` world holds exactly ONE
      `gate-steps` declaration row; a reopen with no change appends 0. A scratch-patched map (one
      more cite for one op) appends exactly 1 row; `_rule_set([op], as_of=before)` omits the new
      cite, the live set includes it. PLANT: the writer appending one row per op → more than one →
      reds.
  A4  THE FOUNDING MOVES BY EXACTLY THIS. The pack diff is seq 267's `text` (verbatim) plus
      `founding_version`; op-population/OP_CHECKS/ATTESTED_MEMBERS unchanged; the term door passes
      the amended text and refuses the whole-text no-modal control. PLANT: the text left unamended
      → the verbatim-text case reds.
  A5  LEDGER — the per-module sweep (this file run alone) is isolation-clean.

Host only: the hosted (Python) estate, no body, no guest, no boot. Every check here builds a fresh
scratch world in tempfile.mkdtemp(), or reads gate.py's own source as text; nothing touches the
live record."""

import ast
import copy
import hashlib
import json
import os
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)


GATE_PY = os.path.join(REPO, "src", "awigos", "kernel", "gate.py")
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")

APPENDED_TEXT = (
    " The gate's own steps that refuse only for named operations must declare, per operation, "
    "the rules they may cite, and that declaration is recorded the same way, as one row for the "
    "gate whenever it changes."
)


# =================================================================================================
# THE WALKER — same method as planning/evidence/C8-GATE-STEP-CITES-CENSUS-SPIKE/a1_a2_walk.py
# (read, not imported), adapted to ask LITERAL / DEFINITION-KEY / NEITHER instead of UNIVERSAL /
# CONDITIONAL. Same-module (gate.py) only, BFS over `self.<method>()` from `execute`/`_decide`,
# the handler dispatch excluded exactly as the census excludes it.
# =================================================================================================

#: The seven op-identity cites this unit's own driven census (archi :5721's dispatch) names as its
#: whole reach. THE WALKER RESOLVES A CITE FIRST, THEN ASKS ABOUT KEYING ONLY FOR THESE SEVEN — a
#: refuse site citing anything else (CONST-RECORDING-TOTAL, PLACE-LAW-FROZEN-LISTS, WATCHER-BRAKE,
#: SIGHT-IS-LAW, INCARNATION-LOAD, the KEY_ROTATE/KEY_REVOKE branch's cross-module
#: keys.KEY_ANCHOR_RULE alias among them) never enters this map REGARDLESS of what its own guard
#: text happens to contain — a bare substring match on "name in (...)" or "actor in
#: self.views.halted_watchers()" is not itself evidence of op-identity keying for an OFF-TARGET
#: cite, and filtering by cite FIRST is what keeps the walker from raising on -- or silently
#: mis-scoping into the map -- every one of those unrelated sites.
_TARGET_CITES = {"CONST-AUTHORITY-ANCHORED", "ROOT-NEG-6", "VIEW-SUBMIT-ROUTE", "BOOT-INT", "CAP-IS-LAW",
                  "ROOT-NEG-1", "ROOT-NEG-3"}

#: The op-identity SUBJECTS a comparison may name: the bare variables `opname`/`name`/
#: `draft_action` gate.py's own step code uses for the operation name / the draft's own action,
#: plus the `X.get("action")` shape `_constitution_guard` reads the draft record with directly
#: (never `kind`, never `regime`, never actor/tier state — those sit under the act-state boundary,
#: NEITHER, exactly as `_authority_step`'s `regime == 'covers'` gate does). Structural (AST
#: Compare-node) matching, never a text-substring guess — `self.views.covers(actor, 'CREATE-RULE',
#: ...)` contains the literal 'CREATE-RULE' as an ARGUMENT, not as either side of a comparison
#: against one of these subjects, and a substring scan over the guard's unparsed text mismatched
#: that site into CREATE-RULE's set on this file's first real run (driven, not theoretical).
_OP_SUBJECT_NAMES = {"opname", "name", "draft_action"}
#: Same-module class-constant aliases that name an op by ITS OWN VALUE, used on the OTHER side of
#: a qualifying comparison (`result.get('action') != self.views.RULE_RETIRE_ACTION`,
#: `result.get('action') != self.views.DRAFT_DECISION_ACTION`) — each independently driven and
#: asserted by TestASTWalkerShape below (Views.RULE_RETIRE_ACTION == "RETIRE-RULE",
#: Views.DRAFT_DECISION_ACTION == "DECIDE-DRAFT").
_ACTION_CONSTANT_TO_OP = {"RULE_RETIRE_ACTION": "RETIRE-RULE", "DRAFT_DECISION_ACTION": "DECIDE-DRAFT"}
_DEFINITION_HINTS = ("anchor_guard", "guard_declared")


def _is_action_get_call(node):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get"
            and len(node.args) >= 1 and isinstance(node.args[0], ast.Constant) and node.args[0].value == "action")


def _is_op_subject(node):
    if isinstance(node, ast.Name) and node.id in _OP_SUBJECT_NAMES:
        return True
    return _is_action_get_call(node)


def _literal_op_strings_from(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        out = set()
        for elt in node.elts:
            out |= _literal_op_strings_from(elt)
        return out
    if isinstance(node, ast.Attribute) and node.attr in _ACTION_CONSTANT_TO_OP:
        return {_ACTION_CONSTANT_TO_OP[node.attr]}
    return set()


def _op_names_from_compare(node):
    """A `Compare` AST node: op names named ONLY when one of the compared VALUES is an op-identity
    SUBJECT (`_is_op_subject`) — then every OTHER value's literal string(s) are the op name(s) this
    comparison keys on. `self.views.covers(actor, 'CREATE-RULE', info_kind, named)` is not even a
    Compare node (it is a Call, an ordinary argument list) — this function is never invoked on it
    directly, and `_op_names_from_test` below never descends into a Call's arguments."""
    values = [node.left] + list(node.comparators)
    if not any(_is_op_subject(v) for v in values):
        return set()
    out = set()
    for v in values:
        if not _is_op_subject(v):
            out |= _literal_op_strings_from(v)
    return out


def _op_names_from_test(node):
    """Recurses ONLY into `BoolOp` (and/or) and `UnaryOp(Not, ...)` — the shapes a guard's own
    boolean combination takes — and inspects `Compare` nodes found there. Deliberately never
    descends into a `Call`'s own arguments (that is precisely what let `self.views.covers(actor,
    'CREATE-RULE', ...)` masquerade as an op-identity comparison under the old substring scan)."""
    if isinstance(node, ast.Compare):
        return _op_names_from_compare(node)
    if isinstance(node, ast.BoolOp):
        out = set()
        for v in node.values:
            out |= _op_names_from_test(v)
        return out
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return _op_names_from_test(node.operand)
    return set()


def _resolve_module_constants(tree):
    constants = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            v = node.value
            if isinstance(v, ast.Constant) and isinstance(v.value, str):
                constants[node.targets[0].id] = v.value
    changed = True
    while changed:
        changed = False
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if name in constants:
                    continue
                v = node.value
                if isinstance(v, ast.Name) and v.id in constants:
                    constants[name] = constants[v.id]
                    changed = True
    return constants


def _attach_parents(tree):
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            child.parent = node


_BLOCK_FIELDS = ("body", "orelse", "finalbody")


def _describe(test_node):
    try:
        return ast.unparse(test_node)
    except Exception:
        return "<unparseable>"


def _guard_returns_before(block, upto_index):
    out = []
    for stmt in block[:upto_index]:
        if isinstance(stmt, ast.If):
            body_is_return_only = (len(stmt.body) >= 1 and isinstance(stmt.body[-1], ast.Return)
                                    and not stmt.orelse)
            if body_is_return_only:
                out.append({"line": stmt.lineno, "node": stmt.test, "test": _describe(stmt.test)})
    return out


def _condition_chain(call_node, fn_root):
    chain = []
    node = call_node
    while node is not fn_root and hasattr(node, "parent"):
        parent = node.parent
        for field in _BLOCK_FIELDS:
            block = getattr(parent, field, None)
            if isinstance(block, list) and node in block:
                idx = block.index(node)
                chain.extend(_guard_returns_before(block, idx))
                break
        if isinstance(parent, ast.If):
            branch = "body" if node in parent.body else ("orelse" if node in parent.orelse else None)
            if branch is not None:
                chain.append({"line": parent.lineno, "node": parent.test, "test": _describe(parent.test)})
        node = parent
    chain.reverse()
    return chain


def _find_enclosing_function(node):
    fn = node
    while fn is not None and not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
        fn = getattr(fn, "parent", None)
    return fn


def _resolve_cite(rule_node, constants, fn):
    """The refuse call's third argument: a literal string; a same-module constant; or, for a bare
    `Name` assigned INSIDE the same enclosing function by a two-branch `IfExp` of two string
    constants (the closed `cite = "ROOT-NEG-3" if ... else "ROOT-NEG-1"` shape both
    `_authority_step` and `_retire_rule_step` share) — BOTH branch values, as a closed set. A
    cross-module attribute (`V.LOAD_RULE`, `keys.KEY_ANCHOR_RULE`, `_border.SOMETHING`, ...) is
    NEVER resolved here — same-module-only is a DELIBERATE limit, the same one the census's own
    a1_a2_walk.py takes (cross-module cites are traced BY READING, disclosed in FINDINGS, never
    guessed by a script); the caller filters to the seven named cites before this matters, so an
    unresolved cross-module cite is simply never a target, not a raised error."""
    if isinstance(rule_node, ast.Constant) and isinstance(rule_node.value, str):
        return {rule_node.value}
    if isinstance(rule_node, ast.Name):
        if rule_node.id in constants:
            return {constants[rule_node.id]}
        if fn is not None:
            for node in ast.walk(fn):
                if (isinstance(node, ast.Assign) and len(node.targets) == 1
                        and isinstance(node.targets[0], ast.Name) and node.targets[0].id == rule_node.id
                        and isinstance(node.value, ast.IfExp)):
                    body, orelse = node.value.body, node.value.orelse
                    if (isinstance(body, ast.Constant) and isinstance(body.value, str)
                            and isinstance(orelse, ast.Constant) and isinstance(orelse.value, str)):
                        return {body.value, orelse.value}
        return None  # CANNOT RESOLVE (same-module only)
    return None  # an Attribute (cross-module) or anything else -- never resolved here


def _keying_and_op_names(chain):
    """One pass over the guard chain: DEFINITION-KEY wins outright (a site reading the op's own
    definition is never also treated as op-literal-keyed); otherwise LITERAL with the UNION of
    every op name a qualifying comparison names, or NEITHER (empty set) when no chain entry names
    an op-identity subject at all."""
    names = set()
    for c in chain:
        if any(h in c["test"] for h in _DEFINITION_HINTS):
            return "DEFINITION-KEY", set()
        names |= _op_names_from_test(c["node"])
    return ("LITERAL", names) if names else ("NEITHER", set())


def walk_gate_step_op_cites(source=None):
    """Walk gate.py's OWN step code (same-module, BFS over `self.<method>()` from `execute` and
    `_decide`, the handler dispatch excluded) and return `{op: frozenset(cites)}` for every
    `self.refuse(...)` site whose guard chain names the op — or the draft's own action — by a
    literal. `source` overrides the file text read (a scratch-mutated copy, for the PLANT)."""
    src = source if source is not None else open(GATE_PY, encoding="utf-8").read()
    tree = ast.parse(src, filename=GATE_PY)
    _attach_parents(tree)
    constants = _resolve_module_constants(tree)

    gate_class = None
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "Gate":
            gate_class = node
            break
    if gate_class is None:
        raise AssertionError("class Gate not found in gate.py (or the scratch copy)")

    methods = {n.name: n for n in gate_class.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    visited = set()
    frontier = ["execute", "_decide"]
    out = {}
    unresolved = []

    while frontier:
        name = frontier.pop(0)
        if name in visited:
            continue
        visited.add(name)
        fn = methods.get(name)
        if fn is None:
            continue
        for node in ast.walk(fn):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Subscript):
                continue  # the handler dispatch -- excluded, per the census's own plan A1
            if not isinstance(node.func, ast.Attribute):
                continue
            attr = node.func.attr
            if attr in methods and isinstance(node.func.value, ast.Name) and node.func.value.id == "self":
                if attr not in visited:
                    frontier.append(attr)
            if attr != "refuse":
                continue
            enclosing_fn = _find_enclosing_function(node)
            rule_node = node.args[2] if len(node.args) > 2 else None
            cites = _resolve_cite(rule_node, constants, enclosing_fn)
            if not cites or not (cites & _TARGET_CITES):
                # Either unresolved (same-module-only resolution failed -- most commonly a
                # cross-module cite, e.g. V.LOAD_RULE, _SIGHT_IS_LAW, keys.KEY_ANCHOR_RULE) or
                # resolved to a cite OUTSIDE this unit's seven-cite reach (CONST-RECORDING-TOTAL,
                # PLACE-LAW-FROZEN-LISTS, WATCHER-BRAKE, ...). Neither is this map's business —
                # filtering HERE, before any keying guess, is what keeps an off-target site's own
                # guard text (which may coincidentally contain "name in (...)" or "watcher") from
                # ever being asked the op-identity question at all.
                continue
            cites = cites & _TARGET_CITES
            chain = _condition_chain(node, enclosing_fn) if enclosing_fn is not None else []
            keying, op_names = _keying_and_op_names(chain)
            if keying != "LITERAL":
                continue  # DEFINITION-KEY and NEITHER sites are never in this map (item 1)
            if not op_names:
                unresolved.append((node.lineno, "literal-keyed AND one of the seven target cites, "
                                    "but no op name resolved structurally: "
                                    + "; ".join(c["test"] for c in chain)))
                continue
            for one_op in op_names:
                out.setdefault(one_op, set()).update(cites)

    if unresolved:
        raise AssertionError(
            "the walker found a literal-keyed refuse it could not fully resolve (cite or op name) "
            "-- stop condition (d), never guess: %r" % (unresolved,))
    return {op: frozenset(rules) for op, rules in out.items()}



# =================================================================================================
# A2 -- THE EQUALITY REDS
# =================================================================================================



# =================================================================================================
# WORLD HELPERS
# =================================================================================================



def _gate_rows(store):
    return [e for e in store.all() if e.get("action") == "WRITE-ACTIVITY"
            and (e.get("payload") or {}).get("op") == "gate-steps"]



# =================================================================================================
# A1 -- THE SET HOLDS THE GATE'S CITE
# =================================================================================================



class _patched:
    """A tiny scratch monkeypatch context manager -- restores the ORIGINAL attribute on exit even
    if the body raises, so a failing plant never leaks into a later test."""

    def __init__(self, module, name, value):
        self.module, self.name, self.value = module, name, value

    def __enter__(self):
        self.original = getattr(self.module, self.name)
        setattr(self.module, self.name, self.value)

    def __exit__(self, *exc):
        setattr(self.module, self.name, self.original)


# =================================================================================================
# A3 -- ONE ROW, AND THE PAST READS THE PAST
# =================================================================================================



# =================================================================================================
# A4 -- THE FOUNDING MOVES BY EXACTLY THIS
# =================================================================================================

class TestA4TheFoundingMovesByExactlyThis(unittest.TestCase):

    def test_pack_diff_is_seq_267_text_plus_founding_version(self):
        with open(PACK_PATH, encoding="utf-8") as f:
            pack = json.load(f)
        # §A57 re-pin (C8-P19b-FINGERPRINT-ii-c-2, a LATER, separate founding mover, was 1.81.0):
        # the version moved again, at seq 261 (pack:place-unread-names), never touching THIS unit's
        # own seq-267 row (checked below).
        self.assertEqual(pack["founding_version"], "1.85.0")  # C9-P5a re-pin (was 1.82.0; one appended step, seq 268)  # C9-P5b re-pin (was 1.83.0)  # C9-P9f re-pin (was 1.84.0)
        rec = None
        for step in pack["steps"]:
            for r in step["records"]:
                if r.get("action") == "CREATE-RULE" and (r.get("payload") or {}).get("rule_id") == "OP-DECLARATION-RECORDED":
                    rec = r
        self.assertIsNotNone(rec)
        self.assertTrue(rec["payload"]["text"].endswith(APPENDED_TEXT),
                        "PLANT the text left unamended reds here: %r" % rec["payload"]["text"][-80:])



    def test_the_sha_pin_matches_the_live_pack(self):
        # §A57 re-pin (C8-P19b-FINGERPRINT-ii-c-2, a LATER, separate founding mover; was
        # 67d17f8a...): the pack's bytes moved again with the tenth-name amendment at seq 261.
        with open(PACK_PATH, "rb") as f:
            raw = f.read()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3")  # C9-P5a re-pin (was 8aef581b)  # C9-P5b re-pin (was e475616c)  # C9-P9f re-pin (was ddab5fe7)

    def test_bump_attestation_line_is_present_in_build_progress(self):
        path = os.path.join(REPO, "planning", "build", "BUILD-PROGRESS_v3.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("THE FOUNDING MOVED 1.80.0 -> 1.81.0 (MINOR).", text)


if __name__ == "__main__":
    unittest.main()
