#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library reader of the kernel's own source: it parses the gate's register calls and the handlers they name, and lists each
# operation the body's own code registers with its declared inputs, its cites, and where its handler's returned record takes its object and its target from; it opens no file of the record, executes no code of the kernel and writes nothing).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""code_registrations.py - THE BODY'S OWN OPERATIONS, READ BY COMMAND FROM THE CODE'S OWN REGISTRATIONS (AWIG-SW6E PART I; archi :11776 (1) (2), :11780).

    python3 -I tools/constitution/code_registrations.py [--src DIR] [--list]

The body's code registers operations on the gate with `gate.register(NAME, META, HANDLER)`. The pack declares none of these definitions, so the translation had nothing to read for them. This module reads each register call outside the pack's own replay
(src/awigos/kernel/opdefs.py, function _register_from_definition: the one place that registers the pack's definitions) and gives, for each operation, THE DEFINITION AS THE CODE STATES IT, in two parts (:11780): the register call (its declared inputs,
required or optional, and its cites, the `rules` of its meta) and the handler's returned record (the input or constant or constructed name that becomes the record's object and target, and its action word). An operation whose register call declares no input
takes the inputs its handler reads into the object and the target. Nothing is typed here: every name comes from the source by the parser, and a slot the parser cannot read is listed as UNREAD, never guessed.

A SLOT is one of: ('input', <name>) the handler reads params[<name>]; ('constant', <value>) a literal or a module constant; ('constructed', <template>) a name built from inputs ('proc:{pid}'); ('none',) the record has no such key; ('unread', <text>).

THE BODY'S OWN THINGS: the names the body's own WRITE-ACTIVITY acts are about, where the call names them by a literal or a constant (about_names); a name held in a variable is listed as run-time, not a thing of the body.
"""
import sys

sys.dont_write_bytecode = True

import ast
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC_DEFAULT = os.path.join(REPO, "src", "awigos")          # read ONLY by the one maker script (make_kept_old_code.py) and by a caller that names a source folder of its own; a making step reads the kept table
KC_NAME = "awigos_constitution_kept_old_code"


def _kc():
    """the kept-table reader, one instance under the one name (AWIG-SW6E BUILD 3A PART 2): this file is run by its path as well as imported, so it is loaded by path."""
    import sys as _sys
    mod = _sys.modules.get(KC_NAME)
    if mod is None:
        spec = importlib.util.spec_from_file_location(KC_NAME, os.path.join(HERE, "kept_old_code.py"))
        mod = importlib.util.module_from_spec(spec)
        _sys.modules[KC_NAME] = mod
        spec.loader.exec_module(mod)
    return mod
REPLAY_FUNCTION = ("opdefs.py", "_register_from_definition")          # the pack's own replay: the one register call that registers definitions the pack states, excluded by archi's rule (:11776 (2))
RECORD_KEYS = ("action", "object", "target", "rule_cited")


class Unread(ValueError):
    pass


def _py_files(src):
    for dp, dn, fn in os.walk(src):
        dn[:] = sorted(d for d in dn if d != "__pycache__")
        for f in sorted(fn):
            if f.endswith(".py"):
                yield os.path.join(dp, f)


class Source(object):
    """Every module of the source parsed once; the module-level string constants of all modules (a name that two modules give two values is dropped, never guessed)."""

    def __init__(self, src=None):
        self.src = src or SRC_DEFAULT
        self.trees = {}
        self.consts = {}
        self.dicts = {}
        seen = {}
        for p in _py_files(self.src):
            with open(p, encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), filename=p)
            rel = os.path.join("src", "awigos", os.path.relpath(p, self.src))          # one stable spelling whatever folder the source is read from
            self.trees[rel] = tree
            body = list(tree.body) + [x for c in tree.body if isinstance(c, ast.ClassDef) for x in c.body]          # module-level and class-level constants
            for n in body:
                if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                    name = n.targets[0].id
                    v = n.value
                    if isinstance(v, ast.Constant) and isinstance(v.value, str):
                        seen.setdefault(name, set()).add(v.value)
                    elif isinstance(v, ast.Dict):
                        self.dicts.setdefault(name, []).append((rel, v))
        for k, vs in seen.items():
            if len(vs) == 1:
                self.consts[k] = next(iter(vs))
        for _round in range(3):          # a constant given as another constant's name (RECOVER_ANCHOR = HANDOVER_ANCHOR)
            for rel, tree in self.trees.items():
                for n in list(tree.body) + [x for c in tree.body if isinstance(c, ast.ClassDef) for x in c.body]:
                    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Name):
                        if n.targets[0].id not in self.consts and n.value.id in self.consts:
                            self.consts[n.targets[0].id] = self.consts[n.value.id]
        for k in list(self.dicts):
            if len(self.dicts[k]) != 1:
                del self.dicts[k]

    def const(self, node, env=None, depth=0):
        """-> the string a node stands for (a literal, a module constant, a local that is one of these, an attribute of a module whose name is a constant) or None."""
        if depth > 6:
            return None
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.Name):
            if env and node.id in env:
                return self.const(env[node.id], env, depth + 1)
            return self.consts.get(node.id)
        if isinstance(node, ast.Attribute):
            return self.consts.get(node.attr)
        return None

    def dict_of(self, node):
        if isinstance(node, ast.Dict):
            return node
        if isinstance(node, ast.Name) and node.id in self.dicts:
            return self.dicts[node.id][0][1]
        return None


def _env_of(fn):
    """{local name: value node} of the single-target assignments in a function body (the last assignment of a name wins; nested defs are not entered)."""
    env = {}
    for n in ast.walk(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            env[n.targets[0].id] = n.value
    return env


def _param_key(node, src, env):
    """-> the input name when node reads params[...] or params.get(...), else None."""
    if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "params":
        return src.const(node.slice, env)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get" and isinstance(node.func.value, ast.Name) and node.func.value.id == "params" and node.args:
        return src.const(node.args[0], env)
    return None


def slot(node, src, env, depth=0):
    if node is None:
        return ("none",)
    if depth > 6:
        return ("unread", "depth")
    k = _param_key(node, src, env)
    if k is not None:
        return ("input", k)
    c = src.const(node, None)
    if c is not None and not (isinstance(node, ast.Name) and env and node.id in env):
        return ("constant", c)
    if isinstance(node, ast.Name) and env and node.id in env:
        return slot(env[node.id], src, env, depth + 1)
    if isinstance(node, ast.JoinedStr):
        parts = []
        for v in node.values:
            if isinstance(v, ast.Constant):
                parts.append(str(v.value))
            elif isinstance(v, ast.FormattedValue):
                s = slot(v.value, src, env, depth + 1)
                parts.append("{%s}" % s[1] if s[0] == "input" else "{?}")
        return ("constructed", "".join(parts))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = slot(node.left, src, env, depth + 1), slot(node.right, src, env, depth + 1)
        ta = a[1] if a[0] == "constant" else ("{%s}" % a[1] if a[0] == "input" else "{?}")
        tb = b[1] if b[0] == "constant" else ("{%s}" % b[1] if b[0] == "input" else "{?}")
        return ("constructed", ta + tb)
    if isinstance(node, ast.Call):        # str(params[x]) and the like: the slot of its one argument
        if len(node.args) == 1 and isinstance(node.func, ast.Name):
            return slot(node.args[0], src, env, depth + 1)
    return ("unread", ast.unparse(node)[:60])


def _find_def(tree, name):
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n
    return None


def _handler_def(tree, node):
    """the handler function a register call names: a Name of a def, or a Call of a factory whose returned inner def is the handler."""
    if isinstance(node, ast.Name):
        return _find_def(tree, node.id)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fac = _find_def(tree, node.func.id)
        if fac is None:
            return None
        ret = [n for n in ast.walk(fac) if isinstance(n, ast.Return) and isinstance(n.value, ast.Name)]
        for r in ret:
            inner = _find_def(fac, r.value.id)
            if inner is not None and inner is not fac:
                return inner
        return fac
    return None


def _record_dicts(fn):
    """the dict displays of a handler that look like a returned record: they carry 'action' and one of 'object' or 'rule_cited'."""
    out = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Dict):
            keys = [k.value for k in n.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)]
            if "action" in keys and ("object" in keys or "rule_cited" in keys):
                out.append(n)
    return out


def _reads(fn, src, env):
    out = []
    for n in ast.walk(fn):
        k = _param_key(n, src, env)
        if k and k not in out:
            out.append(k)
    return out


def _params_of(meta, src):
    """-> {input name: 'required' | 'optional' | text} of the meta's params dict, or {} when it is not a literal dict."""
    d = src.dict_of(meta)
    out = {}
    if d is None:
        return out
    for k, v in zip(d.keys, d.values):
        if isinstance(k, ast.Constant) and k.value == "params":
            pd = src.dict_of(v)
            if pd is not None:
                for pk, pv in zip(pd.keys, pd.values):
                    name = src.const(pk) if pk is not None else None
                    val = src.const(pv)
                    if name is not None:
                        out[name] = val if val is not None else "?"
    return out


def _list_of(meta, key, src):
    d = src.dict_of(meta)
    out = []
    if d is None:
        return out
    for k, v in zip(d.keys, d.values):
        if isinstance(k, ast.Constant) and k.value == key and isinstance(v, (ast.List, ast.Tuple)):
            for e in v.elts:
                c = src.const(e)
                if c is not None:
                    out.append(c)
    return out


def _kinds_of(meta, src):
    d = src.dict_of(meta)
    out = {}
    if d is None:
        return out
    for k, v in zip(d.keys, d.values):
        if isinstance(k, ast.Constant) and k.value == "param_kinds":
            pd = src.dict_of(v)
            if pd is not None:
                for pk, pv in zip(pd.keys, pd.values):
                    name, val = src.const(pk), src.const(pv)
                    if name is not None and val is not None:
                        out[name] = val
    return out


def _names_of_call(call, tree, src):
    """-> the operation names a register call registers: its first argument as a string, or the names a loop over a module dict's items or values gives it."""
    a = call.args[0]
    c = src.const(a)
    if c is not None:
        return [c]
    if isinstance(a, ast.Name):
        for n in ast.walk(tree):
            if isinstance(n, ast.For) and any(isinstance(x, ast.Name) and x.id == a.id for x in ast.walk(n.target)) and isinstance(n.iter, ast.Call) and isinstance(n.iter.func, ast.Attribute) and n.iter.func.attr in ("items", "values"):
                d = src.dict_of(n.iter.func.value)
                if d is not None:
                    vals = [src.const(v) for v in d.values]
                    if all(v is not None for v in vals):
                        return vals
    return None


def _enclosing(tree, call):
    best = None
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(x is call for x in ast.walk(n)):
                best = n if best is None or n.lineno >= best.lineno else best
    return best


# AWIG-SW6E PART LF-1 STEP 2 (design/87 ADDENDUM 5): THE THREE SOURCES OF A NAME. A registration's names are listed each WITH ITS SOURCE: DECLARED (the register call's params), READ (the handler reads it from the act's params, in any form this parser
# follows, down the same-source functions that receive the params whole), RETURNED (a key of the payload that the handler returns and that is NOT the handed-in value itself: the code makes it). A name the parser cannot follow is UNREAD, never guessed.
# A SEAM is a read name that the architect's ruling names as no detail of the act: it is listed apart and never laid. The ruling is the one source of this list (a ruling names it; no seam is found by its spelling).
SEAMS = {("ATTEST-ENGINE", "src_dir"): "design/87 ADDENDUM 5: a name read only so that a test can point the attestation at another tree; listed as a seam, never laid, never declared"}
ECHO_WRAPPERS = ("str", "int", "float", "bool", "list", "dict", "tuple", "sorted")


def _is_params(n, pname="params"):
    """the params of a handler: the name, or `(params or {})`."""
    if isinstance(n, ast.Name):
        return n.id == pname
    return isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or) and any(_is_params(v, pname) for v in n.values)


def _read_key(node, src, env, pname="params"):
    """-> (the input name, True) when node reads params[...] or params.get(...) (also `(params or {}).get(...)`); (None, True) when it reads one by a key the parser cannot read; (None, False) when it is no read."""
    if isinstance(node, ast.Subscript) and _is_params(node.value, pname):
        return src.const(node.slice, env), True
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("get", "pop", "setdefault") and _is_params(node.func.value, pname) and node.args:
        return src.const(node.args[0], env), True
    return None, False


def _def_args(fn):
    return [a.arg for a in fn.args.args]


def _follow_reads(fn, src, tree, pname="params", depth=0, seen=None, subs=None):
    """-> (reads [names], unread [text]) of a function that holds the act's params as the variable pname: its direct reads, and the reads of each same-source function that it hands the params to whole. A call it cannot follow is unread."""
    seen = seen if seen is not None else set()
    env = _env_of(fn)
    reads, unread = [], []
    calls_with_params = []
    subs = subs if subs is not None else set()
    for n in ast.walk(fn):
        k, is_read = _read_key(n, src, env, pname)
        if is_read:
            if k is None:
                unread.append("a read of params by a key that is not a name: %s" % ast.unparse(n)[:50])
            elif k not in reads:
                reads.append(k)
            if k is not None and isinstance(n, ast.Subscript):
                subs.add(k)          # a subscript read is a name the handler requires: it raises where the name is absent
        elif isinstance(n, ast.Call):
            idx = [i for i, a in enumerate(n.args) if _is_params(a, pname)]
            if idx:
                calls_with_params.append((n, idx[0]))
    for call, i in calls_with_params:
        if not isinstance(call.func, ast.Name):
            unread.append("params handed to %s: not followed" % ast.unparse(call.func)[:40])
            continue
        callee = _find_def(tree, call.func.id)
        if callee is None:
            found = [d for t in src.trees.values() for d in [_find_def(t, call.func.id)] if d is not None]
            callee = found[0] if len(found) == 1 else None
        if callee is None or depth >= 4 or id(callee) in seen or i >= len(callee.args.args):
            unread.append("params handed to %s(): not followed" % call.func.id)
            continue
        seen.add(id(callee))
        r2, u2 = _follow_reads(callee, src, tree, callee.args.args[i].arg, depth + 1, seen, subs)
        reads += [x for x in r2 if x not in reads]
        unread += u2
    return reads, unread


def _is_echo(node, src, env, pname="params", depth=0):
    """True when a payload value is the handed-in value itself: a read of params, or a local that is one, in the plain wrappers of ECHO_WRAPPERS."""
    if depth > 5:
        return False
    if _read_key(node, src, env, pname)[1]:
        return True
    if isinstance(node, ast.Name) and node.id in env:
        return _is_echo(env[node.id], src, env, pname, depth + 1)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ECHO_WRAPPERS and len(node.args) == 1:
        return _is_echo(node.args[0], src, env, pname, depth + 1)
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
        return all(_is_echo(v, src, env, pname, depth + 1) or isinstance(v, (ast.Constant, ast.Dict, ast.List)) for v in node.values) and any(_is_echo(v, src, env, pname, depth + 1) for v in node.values)
    if isinstance(node, ast.IfExp):
        return _is_echo(node.body, src, env, pname, depth + 1) and _is_echo(node.orelse, src, env, pname, depth + 1)
    return False


def _payload_keys(recs, src, env, pname):
    """-> ([(key, echo?)], [unread text]) of the payload of the returned record displays: the keys of a dict display (or of a local that is one); a payload that is not read is unread."""
    out, unread = [], []
    for rd in recs:
        node = None
        for k, v in zip(rd.keys, rd.values):
            if isinstance(k, ast.Constant) and k.value == "payload":
                node = v
        if node is None:
            continue
        d = node if isinstance(node, ast.Dict) else (env.get(node.id) if isinstance(node, ast.Name) else None)
        if not isinstance(d, ast.Dict):
            unread.append("the returned payload is no dict display: %s" % ast.unparse(node)[:50])
            continue
        for k, v in zip(d.keys, d.values):
            kk = src.const(k) if k is not None else None
            if kk is None:
                unread.append("a payload key that is not a name: %s" % (ast.unparse(k)[:40] if k is not None else "**"))
            elif kk not in [x for x, _e in out]:
                out.append((kk, _is_echo(v, src, env, pname)))
    return out, unread


def read_source(src_dir=None):
    """THE READING OF THE SOURCE ITSELF (the maker's, or a caller that names a source folder). -> [registration] sorted by (file, line, name); each a dict: op, file, line, params {name: required|optional}, rules [cites], kinds {param: kind word}, inputs_read [names the handler reads], object, target, action (slots), handler (name), listed (why a slot is unread)."""
    src = Source(src_dir)
    out = []
    for rel, tree in src.trees.items():
        for call in [n for n in ast.walk(tree) if isinstance(n, ast.Call)]:
            f = call.func
            if not (isinstance(f, ast.Attribute) and f.attr == "register" and isinstance(f.value, ast.Name) and f.value.id == "gate" and len(call.args) >= 3):
                continue
            enc = _enclosing(tree, call)
            if enc is not None and (os.path.basename(rel), enc.name) == REPLAY_FUNCTION:
                continue
            names = _names_of_call(call, tree, src)
            meta = call.args[1]
            md = src.dict_of(meta)
            if md is None and isinstance(call.args[1], ast.Call) and isinstance(call.args[1].func, ast.Name):          # the shared meta of a loop: the meta function's returned dict
                mf = _find_def(tree, call.args[1].func.id)
                rets = [n.value for n in ast.walk(mf) if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict)] if mf is not None else []
                meta = rets[0] if rets else meta
            hd = _handler_def(tree, call.args[2])
            hd0 = hd          # LF-1 STEP 2: the handler itself, kept when the record is read from a function it hands back
            env = _env_of(hd) if hd is not None else {}
            recs = _record_dicts(hd) if hd is not None else []
            if hd is not None and not recs:          # the handler hands back the draft of a named function of its module: that function's returned record (one step)
                for rn in [n for n in ast.walk(hd) if isinstance(n, ast.Return) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)]:
                    hd2 = _find_def(tree, rn.value.func.id)
                    if hd2 is not None and _record_dicts(hd2):
                        hd, recs = hd2, _record_dicts(hd2)
                        env = _env_of(hd2)
                        break
            obj = tgt = act = ("none",)
            listed = []
            if recs:
                r0 = recs[0]
                for key in ("object", "target", "action"):
                    node = None
                    for rd in recs:
                        for k, v in zip(rd.keys, rd.values):
                            if isinstance(k, ast.Constant) and k.value == key:
                                node = v
                        if node is not None:
                            break
                    s = slot(node, src, env)
                    if key == "object":
                        obj = s
                    elif key == "target":
                        tgt = s
                    else:
                        act = s
            elif hd is None:
                listed.append("handler not found")
            else:
                listed.append("no returned record read")
            hargs = _def_args(hd0) if hd0 is not None else []
            pname = hargs[1] if len(hargs) > 1 else "params"
            subs = set()
            f_reads, f_unread = _follow_reads(hd0, src, tree, pname, 0, None, subs) if hd0 is not None else ([], ["handler not found"])
            pay, pay_unread = _payload_keys(recs, src, env, pname) if recs else ([], [])
            for nm in (names or []):
                params = _params_of(meta, src)
                reads = _reads(hd, src, env) if hd is not None else []
                row = {"op": nm, "file": rel, "line": call.lineno, "params": params, "rules": _list_of(meta, "rules", src), "kinds": _kinds_of(meta, src),
                       "inputs_read": reads, "object": obj, "target": tgt, "action": act, "handler": getattr(hd, "name", None), "listed": list(listed)}
                row.update(names_of(nm, params, f_reads, pay, f_unread + pay_unread, subs))
                for nm_slot in ("object", "target", "action"):
                    if row[nm_slot][0] == "unread":
                        row["listed"].append("%s slot unread: %s" % (nm_slot, row[nm_slot][1]))
                out.append(row)
            if names is None:
                out.append({"op": None, "file": rel, "line": call.lineno, "params": {}, "rules": [], "kinds": {}, "inputs_read": [], "object": obj, "target": tgt, "action": act, "handler": None,
                            "listed": ["the registered name is not a literal, a constant or a loop over a module dict: %s" % ast.unparse(call.args[0])[:60]]})
    out.sort(key=lambda r: (r["file"], r["line"], r["op"] or ""))
    return out


def names_of(op, params, reads, payload, unread, subs=()):
    """-> {"names": [(name, source, detail)], "told": [names declared or read], "made": [names returned and made], "seams": [(name, ruling)], "unread_names": [text]} of one registration, each name WITH ITS SOURCE (design/87 ADDENDUM 5).
    detail: for a declared name its word (required or optional), for a returned name 'made' or 'echo' (the handed-in value itself: told, not made)."""
    names, told, made, seams = [], [], [], []
    for n, w in params.items():
        names.append((n, "declared", w))
        told.append(n)
    for n in reads:
        if n in params:
            continue
        if (op, n) in SEAMS:
            seams.append((n, SEAMS[(op, n)]))
            names.append((n, "read", "seam"))
            continue
        names.append((n, "read", "required" if n in subs else "optional"))          # a subscript read on the handler's own path is required; a get is optional (archi :12726 (5))
        told.append(n)
    for n, echo in payload:
        names.append((n, "returned", "echo" if echo else "made"))
        if not echo:
            made.append(n)
    return {"names": names, "told": told, "made": made, "seams": seams, "unread_names": list(unread)}


def about_names_source(src_dir=None):
    """THE READING OF THE SOURCE ITSELF (the maker's, or a caller that names a source folder). -> (names, runtime): the 'about' names of the body's own WRITE-ACTIVITY acts that a call gives by a literal or a module constant, each with its file:line; and the calls whose 'about' is held in a variable (run-time names, listed, never things of the body)."""
    src = Source(src_dir)
    names, runtime = [], []
    for rel, tree in src.trees.items():
        for call in [n for n in ast.walk(tree) if isinstance(n, ast.Call)]:
            if not (isinstance(call.func, ast.Attribute) and call.func.attr == "execute" and len(call.args) >= 3):
                continue
            if src.const(call.args[0]) != "WRITE-ACTIVITY":
                continue
            d = call.args[2]
            if not isinstance(d, ast.Dict):
                runtime.append((rel, call.lineno, "params not a dict display"))
                continue
            for k, v in zip(d.keys, d.values):
                if isinstance(k, ast.Constant) and k.value == "about":
                    c = src.const(v)
                    if c is not None:
                        names.append((c, rel, call.lineno))
                    else:
                        runtime.append((rel, call.lineno, ast.unparse(v)[:50]))
    names.sort(key=lambda t: (t[0], t[1], t[2]))
    return names, sorted(runtime)


def _thaw_reg(r):
    r = dict(r)
    for k in ("object", "target", "action"):
        r[k] = tuple(r[k])
    if "names" in r:
        r["names"] = [tuple(x) for x in r["names"]]
        r["seams"] = [tuple(x) for x in r["seams"]]
    return r


def read(src_dir=None):
    """-> [registration] as read_source gives it. With no folder named, THE KEPT TABLE answers (made once from the old code by tools/constitution/make_kept_old_code.py; each line cites the old file and line); a folder named is read as source."""
    if src_dir is not None:
        return read_source(src_dir)
    kc = _kc()
    return [_thaw_reg(a) for _k, a, _c in kc.of_kind(kc.load(kc.REGISTRATIONS), "reg")]


def about_names(src_dir=None):
    """-> (names, runtime) as about_names_source gives them; no folder named: the kept table answers."""
    if src_dir is not None:
        return about_names_source(src_dir)
    kc = _kc()
    t = kc.load(kc.REGISTRATIONS)
    return [tuple(a) for _k, a, _c in kc.of_kind(t, "about")], [tuple(a) for _k, a, _c in kc.of_kind(t, "runtime")]


def own_things(src_dir=None):
    """-> the sorted distinct names of the body's own things: the 'about' names of about_names, and the constant object of each registered operation's record (the attestation's 'engine')."""
    names, _rt = about_names(src_dir)
    out = set(n for n, _f, _l in names)
    for r in read(src_dir):
        if r["object"][0] == "constant":
            out.add(r["object"][1])
    return sorted(out)


def definition_of(reg):
    """-> the definition dict of one registration in the generator's own words: law_cited (the first cite), object_param / object_const / object_derive, target_param, inputs (declared, then the slot inputs the register call left out)."""
    d = {"law_cited": (reg["rules"] or [None])[0]}
    ins = list(reg["params"])
    for key, slot_ in (("object", reg["object"]), ("target", reg["target"])):
        if slot_[0] == "input":
            if slot_[1] not in ins:
                ins.append(slot_[1])
            d["%s_param" % key] = slot_[1]
        elif slot_[0] == "constant":
            d["%s_const" % key] = slot_[1]
        elif slot_[0] == "constructed":
            d["%s_derive" % key] = {"tpl": slot_[1]}
    for k in reg["inputs_read"]:
        if k not in ins and not reg["params"]:
            ins.append(k)
    d["inputs"] = ins
    return d


def main(argv):
    src = None
    if "--src" in argv:
        src = argv[argv.index("--src") + 1]
    regs = read(src)
    for r in regs:
        print("%s:%s\t%s\tparams=%s\trules=%s\tobject=%s\ttarget=%s\taction=%s\tread=%s\tlisted=%s" % (r["file"], r["line"], r["op"], ",".join("%s:%s" % kv for kv in r["params"].items()), ",".join(r["rules"]), r["object"], r["target"], r["action"], ",".join(r["inputs_read"]), "; ".join(r["listed"])))
    names, rt = about_names(src)
    print("# about names of the body's own WRITE-ACTIVITY acts:")
    for n, f, l in names:
        print("%s\t%s:%s" % (n, f, l))
    print("# about held in a variable (run-time, listed):")
    for f, l, t in rt:
        print("%s:%s\t%s" % (f, l, t))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
