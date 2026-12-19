#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E BUILD 3A PART 2 (the exec plan AWIG-SW6E-BUILD-3A-2-OF-2; archi's [A1], [A2], board :13008): THE READER OF THE KEPT TABLES OF THE OLD CODE.
# The making steps read the old Python part (src/awigos) in four places: the register calls of the code (code_registrations.py), the fold functions of the views and the authority module and the writers of the key rule_id (declared_in_record.py),
# the old view kinds (reader.py). Each reading is KEPT: made ONCE by one script (tools/constitution/make_kept_old_code.py, the only file of this set that opens the old code) into a table in the method folder.
# A kept line is:  <kind> TAB <key> TAB <the answer, JSON> TAB <the old file and line it was read from: src/awigos/...py:N>
# A table's header names, for each old file the script read, `# OLD-FILE <path> sha256 <hex>`; a table whose key is a record or a definition of the pack also carries `# PACK-SHA256 <hex>` and a making step that
# meets another pack REFUSES by name (kept-table-other-pack). A line that cites no old file and line is refused at load (kept-line-cites-nothing). This module opens no file under src/awigos and imports nothing of the old part.
# NO ROW OF THE LAW TABLE IS ADDED. NON-GOAL: no offensive capability. Validate by running and reading. Full declaration: SCOPE-STATEMENT.md.
import hashlib
import json
import os
import re
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MODULE_NAME = "awigos_constitution_kept_old_code"          # the one name the tools register this module under, so that each of them reads ONE instance
MAKER = "tools/constitution/make_kept_old_code.py"
REGISTRATIONS = "AWIG-KEPT-OLD-CODE-REGISTRATIONS-2026-12-06.tsv"
VIEWS = "AWIG-KEPT-OLD-VIEWS-READINGS-2026-12-06.tsv"
CITE = re.compile(r"^src/awigos/[A-Za-z0-9_./-]+\.py:[1-9][0-9]*$")
SHA = re.compile(r"^[0-9a-f]{64}$")


class KeptRefused(Exception):
    """a table that is not whole, a line that cites nothing, a reading the table does not hold, or another pack: `code` names the refusal."""
    def __init__(self, code, message):
        Exception.__init__(self, "%s: %s" % (code, message))
        self.code = code


def table_path(name):
    return os.path.join(REPO, "planning", "method", name)


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


_TABLES = {}


def load(name_or_path):
    """-> {"pack": sha256 or None, "files": {old file: sha256}, "lines": [(kind, key, answer, cite)]}. Refuses a table that is not whole."""
    path = name_or_path if os.path.isabs(name_or_path) else table_path(name_or_path)
    if path in _TABLES:
        return _TABLES[path]
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as ex:
        raise KeptRefused("kept-table-missing", "the kept table %s cannot be read (%s)" % (path, ex))
    pack, files, lines = None, {}, []
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln:
            continue
        if ln.startswith("#"):
            w = ln[1:].split()
            if len(w) == 2 and w[0] == "PACK-SHA256" and SHA.match(w[1]):
                pack = w[1]
            elif len(w) == 4 and w[0] == "OLD-FILE" and w[2] == "sha256" and SHA.match(w[3]):
                files[w[1]] = w[3]
            continue
        f = ln.split("\t")
        if len(f) != 4 or not f[0] or not f[1]:
            raise KeptRefused("kept-table-malformed", "%s line %d is not <kind> TAB <key> TAB <answer> TAB <cite>" % (path, n))
        if not CITE.match(f[3]):
            raise KeptRefused("kept-line-cites-nothing", "%s line %d cites no old file and line (%r)" % (path, n, f[3]))
        try:
            ans = json.loads(f[2])
        except ValueError:
            raise KeptRefused("kept-table-malformed", "%s line %d holds an answer that is not JSON" % (path, n))
        lines.append((f[0], f[1], ans, f[3]))
    if not files:
        raise KeptRefused("kept-table-malformed", "%s names no OLD-FILE it was made from" % path)
    t = _TABLES[path] = {"pack": pack, "files": files, "lines": lines}
    return t


def of_kind(table, kind):
    return [(k, a, c) for kd, k, a, c in table["lines"] if kd == kind]


def one(table, kind, key):
    """the one answer of a kind and a key, or a refusal by name."""
    hits = [(a, c) for kd, k, a, c in table["lines"] if kd == kind and k == key]
    if len(hits) != 1:
        raise KeptRefused("kept-reading-missing", "the kept table holds %d lines of kind %s key %s" % (len(hits), kind, key))
    return hits[0]


def hold_pack(table, pack_path):
    """a table whose key is a record or a definition of the pack: a making step handed another pack REFUSES by name."""
    if table["pack"] is None:
        return None
    have = sha256_file(pack_path)
    if have != table["pack"]:
        raise KeptRefused("kept-table-other-pack", "the pack %s has sha256 %s; the kept table is made over the pack with sha256 %s" % (pack_path, have, table["pack"]))
    return have


def canon(o):
    return json.dumps(o, separators=(",", ":"), ensure_ascii=True)          # insertion order kept: an answer's key order is part of the answer


def make_text(title, files, lines, pack_sha=None):
    """the text of a table: `files` {old file: sha256}, `lines` [(kind, key, answer, cite)] in the order the readers want them."""
    body = ["# %s" % title,
            "# MADE-BY %s   (the one script; it is the only file that opens the old code; no making step does)" % MAKER]
    if pack_sha:
        body.append("# PACK-SHA256 %s" % pack_sha)
    for f in sorted(files):
        body.append("# OLD-FILE %s sha256 %s" % (f, files[f]))
    body.append("# line: <kind> TAB <key> TAB <answer, JSON> TAB <old file:line the answer was read from>")
    for kind, key, ans, cite in lines:
        if not CITE.match(cite):
            raise KeptRefused("kept-line-cites-nothing", "the maker was given a line that cites no old file and line (%r)" % (cite,))
        body.append("%s\t%s\t%s\t%s" % (kind, key, canon(ans), cite))
    return "\n".join(body) + "\n"
