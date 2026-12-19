#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · the front of the shell's writer: the names of the one writer of the package (tools/constitution/one_writer.py) under the shell's own import, and the replay, which asks the checker's reader and compares only; it makes no row and writes no file.
# NON-GOAL: no offensive capability. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""writer.py - THE SHELL's FRONT OF THE ONE WRITER (AWIG-SW6-T1; design/83, P3-1; the architect's word :10663, :11058 (5)).

The code that makes, keeps and builds a written row stands in ONE file, tools/constitution/one_writer.py, in the package of the one decider. This file hands its names to the shell's parts, to experiment/shell/make/make_texts.py and to the tests, so that they keep their names, and holds the replay:
the replay asks the checker's reader (classify) for each row of the copy and compares the writer's rows with the copy's lines, and it writes nothing; it stays here because the one writer names no module of the checker's.
"""
import sys

sys.dont_write_bytecode = True

import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from tools.constitution import loop                  # run only: the one decider's names (the front's own loop, as the tests read it)
from tools.constitution import write_acts as wa      # run only: classify, the replay's own-line ask
from tools.constitution.one_writer import (ALREADY_BORN, CREATE_OP, DIFFERS, GRANT, GRANT_PREFIX, KIND_CLASS, KIND_LINK, NOT_ENDED, NO_RULE, NS, OP_PREFIX, OWNER, PLACES4, READ_BACK_OTHER, REVOKE,   # noqa: F401
                                           STORED_LINE, STORED_REFUSED_LINE, Store, StoreRefused, WriteRefused, Written, Writer, WriterFault, act_of_row, bare_links, birth_row, clock, encode_rows, plain, rows_of)   # noqa: F401
from tools.refound import line_form                  # run only: decode_line


def replay(rec, rows_clock=None):
    """THE REPLAY: every CREATE-OP row of the copy, its write asked at its own line over the one record (write_of, classify: no rebuild per write), the writer's rows for it (its own links as the input, its own cite and times) set against the copy's lines byte for byte.
    -> {class: [line of the birth row]}; the classes are 'equal' (the writer's lines are the copy's), 'refused by the gate', 'an object with a detail', 'a shape the writer does not make' and 'repeat rows' (a row with no write of its own, which the replay takes and a person's act never writes).
    rows_clock: a time text used in place of each row's own (the plant of the clock's time: the equal count falls)."""
    store_words, listed_words = wa.words()
    out = {"equal": [], "refused by the gate": [], "an object with a detail": [], "a shape the writer does not make": [], "repeat rows": []}
    memo = {}
    for p, ln in enumerate(rec.lines, 1):
        row = line_form.decode_line(ln, rec.table)[0]
        if plain(row["action"]) != CREATE_OP:
            continue
        w = rec.write_of(p)
        if w is None:
            out["repeat rows"].append(p)
            continue
        if wa.classify(rec, p, store_words, listed_words, memo=memo)["class"] != wa.ALLOWED:
            out["refused by the gate"].append(p)
            continue
        if isinstance(row.get("object"), line_form.Detailed):
            out["an object with a detail"].append(p)
            continue
        positions = [p] + [x[0] for x in w["links"]]
        decoded = [line_form.decode_line(rec.lines[q - 1], rec.table) for q in positions]
        if any(d[0]["actor"] != OWNER for d in decoded):
            out["a shape the writer does not make"].append(p)
            continue
        cites = [d[0]["rule_cited"] for d in decoded]
        whens = [[rows_clock] * 3 if rows_clock else list(d[1]) for d in decoded]
        try:
            made = encode_rows(rows_of(w["thing"], w["rows"][1:]), rec.table, cites, whens)
        except line_form.LineFormRefused:
            out["a shape the writer does not make"].append(p)
            continue
        out["equal" if made == [rec.lines[q - 1] for q in positions] else "a shape the writer does not make"].append(p)
    return out
