#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · the start of the shell on the stick: before the first line, the SYSTEM makes ONE act of its own through the one writer's SYSTEM entry (the attestation of the engine), asked once of the one decider, stored and read back equal; the digest of the files that decide and write is shown on the start's line and is not recorded.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""start.py - THE STICK's START UNDER THE NEW CONSTITUTION (AWIG-SW6E PART ST-1; archi board :12629, :12639, :12647, :12653).

BEFORE THE SHELL TAKES ITS FIRST LINE the SYSTEM makes ONE act: the attestation, asked as the operation 'attestation' (the row's word), object 'engine', actor SYSTEM. It is asked ONCE by the shell's own ask (tools/constitution/write_acts.py ask) over the shell's own load,
written by the one writer's SYSTEM entry (tools/constitution/one_writer.py write_system), stored by the store as one file and read back equal. AWIG-SW6E PART LF-1 STEP 5 (design/87 ADDENDUM 5): THE ACT HOLDS ITS FOUR MADE DETAILS, kind, members, set_digest and excluded, the details that the operation's declaration rows say are MADE: this code makes them (the entry takes them from here and from no caller), the act's row holds the first and a restating row each of the others.
THE DIGEST IS IN THE RECORD and is shown on the start's line. kind is the word 'attestation'; members is the sha256 of the text of the members' paths (one path and a line end each); excluded is the sha256 of the text of the paths of the tree's tools folder that the program has not loaded. set_digest = sha256 of the text made of one line  <path> TAB <sha256 of the file>  LINE-END  for each MEMBER, the members sorted by path, the text in UTF-8.
THE MEMBERS are read by command, never typed: every file of the stick's tree under tools/ that the running program has loaded (sys.modules), which are the modules that the one decider, the one reader and the one writer load; the path is relative to the tree's root.
A start whose act is refused, whose write is refused, or whose file is not stored and read back equal, STOPS BEFORE THE PROMPT: StartRefused holds the lines of the refusal, in the one writer's and the shell's own words.
The start runs where a stamp stands (on the stick, shell.py main); a typed line never reaches the SYSTEM's entry: the shell's told acts are the owner's.
"""
import hashlib
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.constitution import write_acts as wa      # run only: the shell's own ask
from tools.constitution import one_writer as ow      # run only: the SYSTEM's entry of the one writer (SYSTEM, WriterFault)

OPERATION = "attestation"                            # the operation's row word (archi :12639, mtr :12637)
OBJECT = "engine"
MEMBER_ROOT = "tools"                                # the members are the loaded files of the tree under this folder
START_LINE = "start: the engine's attestation is %d rows from line %d, stored and read back equal. set_digest %s over %d files of the stick's tree that decide and write; THIS DIGEST IS RECORDED: the rows hold kind, members, set_digest and excluded."
MADE_NAMES = ("kind", "members", "set_digest", "excluded")          # the four made names of the attestation, as the declaration rows say them (the writer refuses any other set)
REFUSED_AT_START = "the start stops before the prompt: %s"


class StartRefused(Exception):
    """the start's act was refused, not written, or not stored whole: .lines are the lines of the refusal, shown before the shell ends."""

    def __init__(self, lines):
        Exception.__init__(self, " / ".join(x.strip() for x in lines))
        self.lines = lines


def members(repo=None, modules=None):
    """-> [(path relative to the tree's root, sha256 hex of the file)] sorted by path, of every loaded file under the tree's tools folder: read from sys.modules, never typed."""
    root = os.path.realpath(repo or REPO)
    top = os.path.join(root, MEMBER_ROOT) + os.sep
    found = {}
    for m in list((modules if modules is not None else sys.modules).values()):
        f = getattr(m, "__file__", None)
        if not f or not f.endswith(".py"):
            continue
        real = os.path.realpath(f)
        if real.startswith(top) and os.path.isfile(real):
            with open(real, "rb") as fh:
                found[os.path.relpath(real, root).replace(os.sep, "/")] = hashlib.sha256(fh.read()).hexdigest()
    return sorted(found.items())


def set_digest(items):
    """-> 'sha256:' and the hex digest of the text of one line '<path> TAB <sha256>' and a line end for each member, in the members' order, in UTF-8."""
    text = "".join("%s\t%s\n" % (p, d) for p, d in items)
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def paths_text(paths):
    return "".join("%s\n" % p for p in paths)


def excluded_paths(items, repo=None):
    """-> the paths (relative to the tree's root, sorted) of the python files of the tree's tools folder that the program has not loaded: read by command from the folder, never typed."""
    root = os.path.realpath(repo or REPO)
    held = set(p for p, _d in items)
    found = []
    for dp, dn, fn in os.walk(os.path.join(root, MEMBER_ROOT)):
        dn[:] = [d for d in dn if d != "__pycache__"]
        found += [os.path.relpath(os.path.join(dp, f), root).replace(os.sep, "/") for f in fn if f.endswith(".py")]
    return sorted(p for p in found if p not in held)


def made_details(items, repo=None):
    """-> [(name, value text)]: the four made details of the attestation, made here from the members read by command."""
    sha = lambda text: "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()
    return [("kind", OPERATION), ("members", sha(paths_text([p for p, _d in items]))), ("set_digest", set_digest(items)), ("excluded", sha(paths_text(excluded_paths(items, repo))))]


def told_act(sh):
    """-> the told act of the SYSTEM at the record's next line: no own rows (the one row written is the act's row)."""
    return {"actor": ow.SYSTEM, "operation": OPERATION, "object": OBJECT, "target": OBJECT, "rows": [], "line": len(sh.writer.rec.lines) + 1, "form": None}


def run(sh):
    """THE START: the SYSTEM's one act, asked once, written by the one writer's SYSTEM entry, stored and read back equal. -> (the start's line, the digest, the members); StartRefused before anything is shown otherwise, and the shell's record is the writer's after the act."""
    if sh.writer.store is None:
        raise StartRefused(["no store folder stands: the start's row cannot be stored and read back"])
    items = members()
    digest = set_digest(items)
    written = sh.writer.write_system(told_act(sh), wa.ask, made=made_details(items))
    verdict = written.verdict
    if verdict["verdict"] != "ALLOW":
        raise StartRefused([REFUSED_AT_START % "the decider refuses the attestation"] + sh.answer(verdict) + sh.after_lines(verdict))
    if written.refusal is not None:
        raise StartRefused([REFUSED_AT_START % "the write is refused", "  write:   refused at the write: %s" % written.refusal.words])
    if written.store_refused is not None:
        raise StartRefused([REFUSED_AT_START % "the row is not stored whole", written.stored_line()])
    if written.made is None or written.stored is None:
        raise StartRefused([REFUSED_AT_START % "the row is not written and stored"])
    sh.rec = sh.writer.rec
    return START_LINE % (len(written.made), written.at, digest, len(items)), digest, items
