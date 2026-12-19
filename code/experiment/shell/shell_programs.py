#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a part of the small shell over a kept copy: the word programs (it lists the ten small programs) and the word run (it hands one typed line to one of them, over a list held in memory); it writes no file and no row.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""shell_programs.py - THE SHELL's WORDS programs AND run (AWIG-SH1-K29). The file declares its words last: PART (its class), ORDER, WORDS.

  programs               the three sentences of experiment/kit/PROGRAMS.tsv, then one line for each program that the word run takes (the programs of the data file, then the other programs of the record's catalogue): what it is and one line to type as it stands
  run NAME LINE          one typed LINE (one word or more) handed to the program NAME; each answer is printed as the program prints it; the first line makes the program over a list held IN MEMORY
  run NAME q             ends the program: its finish, then its result line; a later run NAME LINE starts it again over a new list
  run snake              (no line) one tick of Snake with no turn

The word run has one count for each length of a line, from 2 to MOST words (the longest example line of the data file, plus 2); a line longer than that gets the shell's own not-an-ask answer, and a line that ends in '?' the shell's own preview. HYBRID (29 Nov 2026): where the sitting holds the programs' rows (the programs folder beside the copy, read by shell.py) the nine run as Master Record rows through experiment/shell/mr_live.py (the machine of experiment/shell/mr_engine.py); the clock, and any bare part with no sitting, take the older road below.
The word run stands in ONE place of this
file (RUN) and the data file holds each example without it, so another word is one edit. A program's module and the data file are read when first asked, never at import (the shell's scratch trees hold neither). The part writes no file: a program's list lives for the sitting, as the sitting's rows do.
"""
import importlib
import os
import pathlib
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import mr_live as LIVE                        # the nine's Master Record side: the view, the catalogue, the machine and the live screens

LIVE_SPECS = LIVE.LIVE_SPECS
_peek_view = LIVE._peek_view
EXPERIMENT = os.path.dirname(HERE)
DATA = os.path.join(EXPERIMENT, "kit", "PROGRAMS.tsv")
MADE = {}                                     # how many lists of each program this process has made: the name of a list in memory is never made twice
RUN = "run"                                   # the one place of the leading word
MOST = 19                                     # the longest count of the word run: the longest example line of the data file (17 words: 2048) plus the two words 'run NAME'
LIST = "programs"                             # the word that lists them
SAY_NO_NAME = "{run}: no program of the name {name}. Type {list} to see the ten."
SAY_NO_LINE = "{run} {name}: give it a line, for example: {run} {name} {example}"
SAY_NOT_RUNNING = "{run} {name}: it is not running. Start it with a line, for example: {run} {name} {example}"
SAY_REFUSED = "{run} {name}: the program refused this line ({why}). Type {list} for an example line."
SAY_NO_DATA = "{list}: the list of the ten is not on this tree ({why})."


def say(template, **fields):
    return template.format(run=RUN, list=LIST, **fields)


def read_table(path):
    """the data file in sections: '[NAME]' opens one, an empty line and a line that begins with a hash are skipped, a row is its fields with a tab between (the same reading as the programs' own table reader, so that the word programs needs no store)."""
    sections, current = {}, None
    for text in pathlib.Path(path).read_text(encoding="utf-8").split("\n"):
        if not text or text.startswith("#"):
            continue
        if text.startswith("[") and text.endswith("]"):
            current = text[1:-1]
            sections[current] = []
            continue
        sections[current].append(tuple(text.split("\t")))
    return sections


def read_data():
    """-> (the sentences, {word: (folder, module, what, example)}) read from the data file by the programs' own table reader; an Exception of the read is the caller's to answer."""
    if EXPERIMENT not in sys.path:
        sys.path.append(EXPERIMENT)
    table = read_table(DATA)
    sentences = [row[0] for row in table["SENTENCES"]]
    programs = {}
    order = []
    for word, folder, module, what, example in table["PROGRAMS"]:
        programs[word] = (folder, module, what, example)
        order.append(word)
    return sentences, programs, order


def usage_of(count):
    return RUN + " NAME" + " WORD" * (count - 2)


class ShellPrograms(LIVE.MRRows):
    def programs_list(self):
        """the three sentences, then one line for each program that the word run takes (AWIG-SW6E PART 5N, item (e2); mtr :13722): the programs of the data file, in its order, and then the programs of the record's catalogue that the data file does not name, in the catalogue's order.
        Where the sitting holds the programs' rows, a program of the catalogue (on_rows, the reading that run uses: mr_engine.py MRView.catalog) is shown with the catalogue's own sentence and example line, and a program that the catalogue lacks (the clock) with the data file's; with no rows the data file's alone, as before. One list: every name here is a name that run takes."""
        try:
            sentences, programs, order = read_data()
        except Exception as e:
            return [say(SAY_NO_DATA, why=type(e).__name__)]
        held = self._mr_programs() if getattr(self, "_progs_count", 0) else {}
        line = lambda w, what, example: "%s: %s. Try: %s %s %s" % (w, what, RUN, w, example)
        out = [line(w, held[w]["what"], held[w]["example"]) if w in held else line(w, programs[w][2], programs[w][3]) for w in order]
        return list(sentences) + out + [line(w, held[w]["what"], held[w]["example"]) for w in held if w not in programs]

    def on_rows(self, name):
        """a program stands on Master Record rows when the sitting holds the programs' rows and the catalogue of them names it; the clock (no rows) and a bare part (no sitting) take the older road below."""
        if not getattr(self, "_progs_count", 0):
            return False
        return name in self._mr_programs()

    def run_on_rows(self, name, words, example):
        """run NAME with no line opens the live screen; run NAME LINE hands one typed line to the machine over the rows; q ends it (its finish, then its result line)."""
        entry = self._mr_programs()[name]
        held = self.__dict__.setdefault("_programs_held", {})
        spec = LIVE_SPECS.get(name)
        if not words and name not in held:
            return self._open_live(name, entry, spec, None)
        if len(words) == 1 and words[0].isdigit() and spec and spec["mode"] == "tick" and name not in held:
            return self._open_live(name, entry, spec, words[0])
        text = " ".join(words)
        try:
            if name not in held:
                if text == "q":
                    return [say(SAY_NOT_RUNNING, name=name, example=example)]
                held[name] = self._make_mr_program(name, entry)
            machine = held[name]
            self._program_entry().take_decisions()          # AWIG-SW6E PART 5N: the decisions of this step alone (the ticks of a live screen, played before, are not this step's)
            said = list(machine.line(text))
            ended = text == "q" or machine.over()
            if ended:
                machine.finish()
            elif not said and not text:
                said = [say(SAY_NO_LINE, name=name, example=example)]
            decided = self.decided_line(machine)          # after the finish, so that the row that ends the program is counted
            if decided is not None:
                said.append(decided)
            if ended:
                said.append(machine.result())
                del held[name]
            return said
        except Exception as e:
            return [say(SAY_REFUSED, name=name, why=" ".join(str(e).split()) or type(e).__name__)]

    def run_one(self, name, *words):
        """one typed line of one program, over a list in memory; every fault of the program is one line, and the sitting goes on."""
        text = " ".join(words)
        try:
            sentences, programs, order = read_data()
        except Exception as e:
            return [say(SAY_NO_DATA, why=type(e).__name__)]
        if name not in programs:
            if self.on_rows(name):                        # a program of the rows that is not one of the ten (made 29 Nov 2026, NR-B1): the list of the ten is not changed
                return self.run_on_rows(name, words, self._mr_programs()[name]["example"])
            return [say(SAY_NO_NAME, name=name)]
        folder, module, what, example = programs[name]
        if self.on_rows(name):
            return self.run_on_rows(name, words, example)
        held = self.__dict__.setdefault("_programs_held", {})          # the programs of this sitting that are running: name -> (the program, the path of its list)
        from base import store as S
        try:
            if name not in held:
                if text == "q":
                    return [say(SAY_NOT_RUNNING, name=name, example=example)]
                MADE[name] = MADE.get(name, 0) + 1
                path = "memory:%s-%d.list" % (name, MADE[name])
                program = importlib.import_module(module)
                held[name] = (program.make(S.Store(path, memory=True)), path)
            made_program, path = held[name]
            answers = list(made_program.line(text))
            ended = text == "q" or made_program.over()
            if ended:
                made_program.finish()
                answers.append(made_program.result())
                del held[name]
                S.forget(path)
            elif not answers and not text:
                answers = [say(SAY_NO_LINE, name=name, example=example)]
            return answers
        except Exception as e:
            return [say(SAY_REFUSED, name=name, why=" ".join(str(e).split()) or type(e).__name__)]


PART = ShellPrograms
ORDER = 290
WORDS = [{"word": LIST, "count": 1, "method": "programs_list", "usage": LIST, "order": 290}] + [
    {"word": RUN, "count": n, "method": "run_one", "usage": usage_of(n), "order": 300} for n in range(2, MOST + 1)]
