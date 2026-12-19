# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: experiment · a separate small program project on the constitution's math atoms, ordered by the owner on 13 Nov 2026 and widened by him on 21 Nov 2026. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""plant_tamper.py - THE PLANT ON THE LIST (kit).

    python3 experiment/kit/plant_tamper.py experiment/<name> <run folder> [--out DIR]

Copies the run folder's list into DIR (default: the run folder's name and -tamper), changes ONE value of ONE cell row of the copy (the first
line report at the line 2 or later: the text of the line gets a letter pair put in front), replays the copy from its line reports alone and
compares the replay's answers with the run folder's OUT.txt. Prints the first line that differs; exits 0 only when a difference is found
(the check can see the list change).
"""
import argparse
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import typed_line
from base import atoms
from base import store as S
from base.view import View


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("run")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    program = typed_line.load(a.folder)
    out = a.out or os.path.normpath(a.run) + "-tamper"
    rows = S.read_rows(os.path.join(a.run, program.NAME + ".list"))
    view = View.from_rows(rows)
    device, field = str(view.named(program.DEVICE)), str(view.named(program.FIELD))
    target = [r for r in rows if not atoms.distinction(r[2], "CELL") and not atoms.distinction(r[3], device)
              and not atoms.distinction(r[4], field) and r[1] >= 2][0]
    changed = "zz" + target[5]
    os.makedirs(out, exist_ok=True)
    copy = os.path.join(out, program.NAME + "-tampered.list")
    with open(copy, "w", encoding="utf-8", newline="") as f:
        for r in rows:
            row = r if r[0] != target[0] else (r[0], r[1], r[2], r[3], r[4], changed)
            f.write("\t".join(str(v) for v in row) + "\n")
    print("changed row %d (line %d, a line report): %s -> %s" % (target[0], target[1], target[5], changed))
    typed_line.run_replay(program, copy, os.path.join(out, "replay"))
    with open(os.path.join(a.run, "OUT.txt"), encoding="utf-8") as f:
        original = f.read().split("\n")
    with open(os.path.join(out, "replay", "OUT.txt"), encoding="utf-8") as f:
        tampered = f.read().split("\n")
    for i, (was, now) in enumerate(zip(original, tampered), 1):
        if was != now:
            print("first answer line that differs: %d" % i)
            print("  was: %s" % was)
            print("  now: %s" % now)
            return 0
    print("no answer line differs: the check cannot see the change")
    return 1


if __name__ == "__main__":
    sys.exit(main())
