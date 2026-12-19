#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a small shell that reads a kept copy of the record, proposes one typed line to the one decider as one act of the owner, shows the decider's answer, and shows the rows of a declared view through the one reader when the decider allows it; it writes nothing.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell.py - THE SHELL OVER A KEPT COPY (design/83, part P2).

    python3 -I experiment/shell/shell.py [COPY_DIR] [--store FOLDER] < asks        (COPY_DIR default: the copy beside the shell where one stands, else the one place's copy of the tree's seed, by the finder)

  --store FOLDER, or with no --store the first line of the file experiment/shell/store-folder.txt where that file stands: each allowed write is kept as one file in that folder by the one writer (tools/constitution/one_writer.py) and read back; with neither, nothing is stored.

One typed line is one proposed act of the owner:  OPERATION OBJECT TARGET
  the answer shown is the decider's own: ALLOWED or REFUSED, its cite, its by, its detail.
Three reading words:  why  (the rows of the rule the last answer cited)   history ACTOR  (that actor's rows, in record order)
  view NAME  (the owner's VIEW-SERVICE act, with the view as its object and its target, asked of the one decider; ALLOWED, the one reader shows the rows of the view over the copy and its blobs).
A refusal says its kind of no after today's lines (cannot be read; no such thing in that place of the act; no rule allows, with the nearest rules; the view cannot be shown, with what is missing and the rows it concerns); an answer whose own axes hold a situation axis says that it rests on a check that was told.
A line whose last word is  ?  reads only (it sets no last answer): with fewer than three words before it, it lists the things of the axis at that place; with three, it says what Enter would do.
An allowed act and a view read say, as their last line, that this cut wrote no row, except CREATE-OP NAME NAME: the one operation that the one writer (experiment/shell/writer.py) makes. It writes the birth row and the kind link of a new name in RAM only, says the act back with the lines of its rows, and refuses a name that stands.
Every act, at Enter and at '?', and every view read, is asked at the next position, the line where its row would stand.
No file is written but, with a store folder, the one writer's file of each allowed write. The decider is tools/constitution/loop.py's decide, reached through tools/constitution/write_acts.py's ask; the copy is read by write_acts' load; the reader is tools/constitution/reader.py's show over the reader's Record that tools/constitution/declared_in_record.py's make_record builds over the copy and its blobs.
A view has two spellings in the one copy: the decider's table drops a kind prefix such as 'view:' when no other birth holds the bare name, the reader's table keeps it; both are read from the two tables, by the position of the one thing.

THE PARTS (P2W1): the words of the shell stand in files of their own, experiment/shell/shell_*.py, directly in this folder. Each part file holds one class, and declares last: PART (the class), ORDER (its place among the parts), WORDS (its NAMED WORDS: a first word, exact and
case-sensitive as typed, with its count of words, the method that answers it, its usage text and an order number). The class Shell is made of the part classes in their declared order; two parts that declare one named word (the word with its count), or one method name, refuse at import.
When a folder named texts stands beside the copy's folder, its rows (the shell's texts, P2s-1a) are read by the same two readings and placed by the one writer's add_base; experiment/shell/shell_texts.py reads a use's texts from them.
A part that adds a named word adds a file and edits no old file. This file keeps the five fixed tests of handle (no word; the last word '?'; a count other than 3; the write at Enter; the act), the walk over the declared words, and main.
"""
import time
START = time.monotonic()                        # the clock read first, before the parts are read: the time of the start is taken from here

import importlib
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from tools.constitution import write_acts as wa      # run only: the one reader of a copy (load)
from tools.constitution import reader as rd          # run only: the one reader of a view
from tools.constitution import declared_in_record as dr   # run only: the reader's Record over the copy and its blobs
import writer as wr                                  # the one writer module of the shell (CREATE-OP, in RAM)
from shell_screens import on_error_stream            # the one writer of a time line and of a wait line (the error stream, after a flush)
from shell_lines import ACT_NO, DECLARATION_REFUSED, READER_SAYS, WROTE_NO_ROW, NOT_AN_ASK_OPEN, NOT_AN_ASK_JOIN, NOT_AN_ASK_CLOSE     # by reference: one object for every part


def default_copy():
    """-> the copy folder when no argument names one: the copy beside the shell where one stands (the stick's laid tree: no repository and no finder there), else the finder's (the one place's copy of the tree's present seed;
    the finder refuses by name, with the make command to run, where none is made)."""
    beside = os.path.join(HERE, "copy")
    if os.path.isdir(beside):
        return beside
    from tools.probe import stick_copy
    return stick_copy.copy_path()


STAMP_FILE = os.path.join(REPO, "STICK-STAMP")             # on the stick: the tree's root holds the commit of the source in one line; no such file stands in the repository
STORE_FILE = os.path.join(HERE, "store-folder.txt")          # where it stands, its first line is the store folder; no such file stands in the repository
OWN_NAMES = ("handle", "NOT_AN_ASK")                 # the names of the class made here: a part may not define them
WORD_KEYS = ("word", "count", "method", "usage", "order")
FAULT_LINE = "a fault of the shell, not a refusal: %s: %s"          # an answer line of the code: its text cannot be read from a text row when the fault is in the reading of texts


class PartRefused(ImportError):
    """a part file that declares no PART, ORDER or WORDS, or that names a word or a method that another part names."""


def read_parts():
    """-> (the part classes in their declared order, the named words in their declared order): every file shell_*.py directly in this folder, imported by its bare name."""
    found = []
    for name in sorted(os.listdir(HERE)):
        if name.startswith("shell_") and name.endswith(".py"):
            mod = importlib.import_module(name[:-3])
            for need in ("PART", "ORDER", "WORDS"):
                if not hasattr(mod, need):
                    raise PartRefused("%s declares no %s" % (name, need))
            found.append((mod.ORDER, name, mod.PART, mod.WORDS))
    found.sort(key=lambda p: (p[0], p[1]))
    methods, keys, words = {}, {}, []
    for _order, name, cls, declared in found:
        for attr in cls.__dict__:
            if attr.startswith("__"):
                continue
            if attr in OWN_NAMES or attr in methods:
                raise PartRefused("%s names %s, which %s names already" % (name, attr, "shell.py" if attr in OWN_NAMES else methods[attr]))
            methods[attr] = name
        for w in declared:
            if sorted(w) != sorted(WORD_KEYS) or w["method"] not in cls.__dict__:
                raise PartRefused("%s declares a word that is not whole or whose method it does not hold: %r" % (name, w))
            key = (w["word"], w["count"])
            if key in keys:
                raise PartRefused("%s declares %s with %d words, which %s declares already" % (name, key[0], key[1], keys[key]))
            keys[key] = name
            words.append(w)
    words.sort(key=lambda w: (w["order"], w["word"], w["count"]))
    return [p[2] for p in found], words


PARTS, WALK = read_parts()
NOT_AN_ASK = NOT_AN_ASK_OPEN + "".join(NOT_AN_ASK_JOIN + w["usage"] for w in WALK) + NOT_AN_ASK_CLOSE


class Shell(*PARTS):
    NOT_AN_ASK = NOT_AN_ASK

    def __init__(self, copy_dir=None, store=None):
        self.dir = copy_dir or default_copy()
        self.rec = wa.load(self.dir)
        self.writer = wr.Writer(self.rec, wr.Store(store) if store else None)             # the sitting's rows, in RAM, over the copy's lines; with a store folder each allowed write is also one file there
        self._progs_dir, self._progs_first, self._progs_count, self._progs_raw_offset, self._mr_base_view = None, None, 0, 0, None          # the programs' folder beside the copy, the line of its first row, its count of rows, where they start in the writer's base_raw, the Master Record view over them (made once a start by shell_programs)
        self._texts_dir, self._texts_first, self._texts_count, self._uses = None, None, 0, None          # the texts' folder beside the copy, the line of its first row, its count of rows, the text of uses (read once a start by shell_texts)
        beside = os.path.join(os.path.dirname(os.path.abspath(self.dir)), "texts")
        if os.path.isdir(beside):                     # the copy and its texts are one pair: the same two readings read the folder, and the one writer places its rows as base lines
            lines, names = wa.scn.read_copy(beside)
            raw, _names, _table = dr.read_copy(beside)
            self._texts_first, self._texts_count, self._texts_dir = len(self.rec.lines) + 1, len(lines), beside
            progs = os.path.join(os.path.dirname(os.path.abspath(self.dir)), "programs")
            if os.path.isdir(progs):                  # the programs' rows (the nine as Master Record rows) follow the texts' rows: ONE extension of the one writer's base, the texts' rows then the programs', their ids following each other
                p_lines, p_names = wa.scn.read_copy(progs)
                p_raw, _pn, _pt = dr.read_copy(progs)
                self._progs_first, self._progs_count, self._progs_dir = len(self.rec.lines) + len(lines) + 1, len(p_lines), progs
                self._progs_raw_offset = len(raw)     # the programs' rows start here in the writer's base_raw
                lines, raw, names = list(lines) + list(p_lines), list(raw) + list(p_raw), list(names) + list(p_names)
            self.writer.add_base(lines, raw, names)
            self.rec = self.writer.rec
        self.stamp = read_stamp()                     # the commit of the stick's stamp, read once a start; None where no stamp stands (the host)
        self.ended = False                            # the word end sets it; main reads it after each answer
        self.refused_at_write = False                 # the last answer was allowed by the gate and refused by the write
        self.last = None                              # the cite of the last answer: held only inside one start, never written
        self.last_ask = None                          # the last act sent at Enter: (the told act, the decider's whole answer), kept beside the cite and put back with it; held only inside one start, never written, never set at '?'
        self._reader = None                           # the reader's Record, built when the first view is allowed
        self._rtable = None                           # the reader's names table, read when the first view is asked
        self._rlines = None
        self._rbase = None                            # the reader's lines and names table of the copy alone, read once per start

    def handle(self, line):
        words = line.split()
        if not words:
            return []
        typed = self.typed_word()
        if typed and words[0].casefold() == typed.casefold():          # the typed word of B17, read from the record at the ask, in any letter case, with any count of words
            return self.word_law()
        if words[-1] == "?":
            return self.preview(words[:-1])
        for w in WALK:
            if words[0] == w["word"] and len(words) == w["count"]:
                return self.with_refusal(getattr(self, w["method"])(*words[1:]))
        values = self.values_of(words)          # AWIG-SW6E PART 5N: {} for the three words, {name: value} for the three words and name=value pairs after them, None for any other line
        if values is None:
            return [self.NOT_AN_ASK] + self.unread()
        words = words[:3]
        if self.is_written(words):
            return self.with_refusal(self.create_op(words[1], True, values))
        try:
            v = self.propose(*words, **({"values": values} if values else {}))          # a line with no value is asked as it ever was (a subclass's propose that takes no values stays whole)
        except wr.WriteRefused as e:          # a value that the one function (the writer's input_details) cannot write as a detail: the ask is not made
            return self.values_refused(e)
        self.last = v["cite"]
        self.last_ask = (self.asked, v)
        self.refused_at_write = False
        return self.with_refusal(self.answer(v) + self.after_lines(v) + ([WROTE_NO_ROW] if v["verdict"] == "ALLOW" else []))


def handled(sh, line):
    """-> the lines of the answer to one typed line. An error of the shell's own code (an Exception) never ends the sitting: the shell's last cite, refused_at_write and last act are put back to what they were before the line, and the answer is one fault line. A refusal of the reader or of the record tool is no fault: it is shown as the fifth line with its reason."""
    kept = (sh.last, sh.refused_at_write, sh.last_ask)
    try:
        return sh.handle(line)
    except (rd.ViewRefused, dr.Refused) as e:
        sh.last, sh.refused_at_write, sh.last_ask = kept
        try:
            return sh.cannot_show(None, e)
        except Exception as again:
            return [FAULT_LINE % (type(again).__name__, " ".join(str(again).split()))]
    except Exception as e:
        sh.last, sh.refused_at_write, sh.last_ask = kept
        return [FAULT_LINE % (type(e).__name__, " ".join(str(e).split()))]


def read_stamp(path=None):
    """-> the commit in the stamp file: one line of 40 hex (the line end may follow); None for any other content or no file. It reads and writes nothing else."""
    try:
        with open(path or STAMP_FILE, "rb") as fh:
            data = fh.read(64).decode("ascii")
    except (OSError, UnicodeDecodeError):
        return None
    commit = data[:-1] if data.endswith("\n") else data
    return commit if len(commit) == 40 and all(c in "0123456789abcdef" for c in commit) else None


def store_folder(argv):
    """-> (argv without --store and its folder, the store folder or None): --store FOLDER wherever it stands, else the first line of STORE_FILE where that file stands, else None (nothing is stored)."""
    if "--store" in argv:
        at = argv.index("--store")
        if at + 1 >= len(argv):
            raise SystemExit("--store needs a folder")
        return argv[:at] + argv[at + 2:], argv[at + 1]
    if os.path.isfile(STORE_FILE):
        with open(STORE_FILE, encoding="utf-8") as fh:
            first = fh.readline().strip()
        return argv, (first or None)
    return argv, None


def main(argv):
    keys = "--keys" in argv                                    # S2: the flag is taken out wherever it stands, before the copy's folder is read from argv
    argv = [a for a in argv if a != "--keys"]                   # S2
    argv, store = store_folder(argv)                            # SW6-T1: --store and its folder are taken out the same way
    sh = Shell(argv[1] if len(argv) > 1 else None, store)
    if sh.stamp is not None:                                    # ST-1: on the stick (where the stamp stands) the SYSTEM makes its one act of the start before the first line; a refusal ends the start here, before the prompt
        import start
        try:
            line, _digest, _members = start.run(sh)
        except start.StartRefused as e:
            for out in e.lines:
                print(out)
            sys.stdout.flush()
            return 1
        print(line)
        sys.stdout.flush()
    if keys:                                                    # S2: the keys' road: the sitting of experiment/shell/shell_keys.py reads key events on fd 0 and returns; the piped road below stands as it was
        import shell_keys
        return shell_keys.sit(sh, 0, handled, on_error_stream, time.monotonic, START)
    for out in sh.first_screen():
        print(out)
    on_error_stream("started in %.1f s" % (time.monotonic() - START))
    for line in sys.stdin:
        line = line.strip()
        if line:
            began = time.monotonic()
            print("> " + line)
            for out in handled(sh, line):
                print(out)
            on_error_stream("time: %.3f s" % (time.monotonic() - began))
            if sh.ended:
                break
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
