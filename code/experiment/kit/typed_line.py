# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""typed_line.py - THE TYPED-LINE BODY (kit; every program of PLAN-TEN part 2 that is driven by typed lines uses it with no change).

A program is a module that hands over:
    NAME      the name of its folder, also the name of its list file (DIR/<NAME>.list)
    DEVICE    the name of the device thing whose cell on FIELD holds each line as typed
    FIELD     the name of that field
    make(store) -> an object with  line(text) -> [answer lines]   one typed line, one act, the report written first
                                   over() -> bool                  the list has ended
                                   finish()                        end the list when the input ended without an end line
                                   result() -> text                the one result line
Three ways to drive it, each writing DIR/<NAME>.list, DIR/OUT.txt (every answer line, in order) and DIR/RESULT.txt (one line):
    --script FILE --out DIR     a written script: one typed line a line
    --replay LIST --out DIR     the lines are read from the line reports of an earlier list ALONE; nothing else of it is used
    (no mode) --out DIR         a person at the keyboard: lines from the standard input, each answered at once
A blank line is not a typed line: it is skipped and takes no number. The kit holds no number of the program's and no count of its own.
"""
import argparse
import importlib
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
EXPERIMENT = os.path.dirname(HERE)
if EXPERIMENT not in sys.path:
    sys.path.insert(0, EXPERIMENT)

from base import atoms
from base import store as S
from base.view import View


def load(folder):
    """The program of experiment/<folder>: the module experiment/<folder>/<folder>.py."""
    name = os.path.basename(os.path.normpath(folder))
    return importlib.import_module("%s.%s" % (name, name))


def lines_of(program, rows):
    """The typed lines of a list, in order, read from the line reports alone: the cells of the device DEVICE on the field FIELD."""
    view = View.from_rows(rows)
    device = view.named(program.DEVICE)
    field = view.named(program.FIELD)
    return [r[5] for r in rows if not atoms.distinction(r[2], "CELL") and not atoms.distinction(r[3], str(device))
            and not atoms.distinction(r[4], str(field))]


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def run_lines(program, lines, out, echo=False):
    """Drive the program with lines; write the three files in out; return the result line."""
    os.makedirs(out, exist_ok=True)
    store = S.Store(os.path.join(out, program.NAME + ".list"))
    p = program.make(store)
    answers = []
    for text in lines:
        if p.over():
            break
        for answer in p.line(text):
            answers.append(answer)
            if echo:
                print(answer, flush=True)
    p.finish()
    store.close()
    result = p.result()
    _write(os.path.join(out, "OUT.txt"), "".join(a + "\n" for a in answers))
    _write(os.path.join(out, "RESULT.txt"), result + "\n")
    return result


def script_lines(path):
    with open(path, encoding="utf-8") as f:
        return [t for t in f.read().split("\n") if t.strip()]


def run_script(program, script, out, echo=False):
    return run_lines(program, script_lines(script), out, echo)


def run_replay(program, list_path, out, echo=False):
    return run_lines(program, lines_of(program, S.read_rows(list_path)), out, echo)


def run_keys(program, out):
    """A person at the keyboard: each line from the standard input is answered at once."""
    return run_lines(program, (t for t in sys.stdin if t.strip()), out, echo=True)


def main(program, argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--script")
    ap.add_argument("--replay")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        if a.script:
            run_script(program, a.script, a.out, echo=True)
        elif a.replay:
            run_replay(program, a.replay, a.out, echo=True)
        else:
            run_keys(program, a.out)
    except S.ListError as refusal:
        print("REFUSED: %s" % refusal, file=sys.stderr)
        return 2
    return 0
