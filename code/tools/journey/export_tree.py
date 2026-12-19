#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · Vocabulary is OS-architecture and regression tooling
# (a one-way build-time export of a recorded journey tree from a program root, masks over the few screen cells that differ run to run).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""tools/journey/export_tree.py — C9-FB3 A1: THE JOURNEY TREE AS DATA, EXPORTED ONCE AT BUILD TIME.

    python3 tools/journey/export_tree.py INSTALLER_ROOT OUT.json

Runs, on a COPY of INSTALLER_ROOT (never in it), every scenario the program's walk offers in every language it
offers, three times each, through the program's own command (`python3 -B -m prototype.walk`), and writes ONE JSON
file. The interface is the walk's FILES (`NNN.txt` and `index.txt`); this module imports nothing of the installer
(board :6354's law, :6553 Q2). THE BYTE GRAMMAR IS FROZEN (plan A1):

  UTF-8, keys sorted, one space of indent, LF, a final LF:
  {"journey_tree": 1,
   "pin": {"installer_fingerprint_sha256", "python", "source"},
   "walks": [{"scenario", "language", "steps": [{"step", "label", "key", "class", "expected_sha256", "golden", "mask"}]}]}

THE SCENARIO STRING: a scenario is its name; the power cut's second walk (the program's `--next-start`) is written
as the name followed by `--next-start` (the grammar has no further key to carry it, and none is added).

THE MASK (plan A1, R3): a cell is (1-based line, 0-based character offset). A cell that differs in ANY of the three
runs is masked, and the mask is widened to the whole run of ASCII letters and digits around it (a random code or a
hash is one run; a cell of it that happens to agree in all three runs would otherwise flake on the next run at
about one in thirty-six per cell; this widening is the builder's reading of "the differing cells" and is measured in
A0). A masked screen is hashed after every masked cell becomes U+0000, over the UTF-8 of its lines joined with LF
(no final LF). A mask over more than one tenth of a screen's non-blank cells REFUSES the export, naming the step: a
mask that hides most of a screen makes the check empty. When the walk offers `--seed` the export passes it, expects
three equal runs and masks nothing.

CLASSES: INDEPENDENT when the (unmasked) screen is byte-equal to a file in INSTALLER_ROOT/tests/golden at export;
RECORDED otherwise (every masked screen is RECORDED: a golden cannot equal a screen that differs run to run).

EXIT: 0 written; 2 refused (nothing is written, an existing OUT.json is left as it was). Prints the counts, the
seconds and the sha256 of the file written.
"""
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

GRAMMAR = 1
RUNS = 3                       # R3: the mask is derived from three runs
TENTH = 10                     # R3: a mask over 1/TENTH of a screen's non-blank cells refuses
NEXT = "--next-start"
SEED = "1"                     # the value passed to the walk's `--seed` when it offers one
# Per-walk time limit, seconds: DERIVED in A0 (the largest of the 70 measured walk times x 2, next 10 s), source
# planning/evidence/C9-FB3-THE-SCREEN-RUNNER-OVER-THE-INSTALLERS-JOURNEY/A0-ceilings.txt; the test reads that file.
WALK_TIMEOUT_S = 30


class Refused(Exception):
    pass


# ---- masks: shared with run_tree.py, one definition -----------------------------------------------

def screen_lines(data):
    """The lines of a screen file's bytes: UTF-8, split on LF, the final empty piece dropped."""
    lines = data.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def apply_mask(lines, mask):
    """The lines with every masked cell replaced by U+0000, or None when a span lies beyond the screen's lines.
    A line shorter than a span's end is padded with spaces to it (the walk strips trailing blanks)."""
    out = list(lines)
    for line, first, last in mask:
        if line < 1 or line > len(out):
            return None
        text = out[line - 1].ljust(last)
        out[line - 1] = text[:first] + "\x00" * (last - first) + text[last:]
    return out


def picture_sha256(data, mask):
    """The hash a tree names for a screen: of the bytes when the mask is null, else of the masked lines.
    None when the mask cannot be applied or the bytes are not UTF-8."""
    if mask is None:
        return hashlib.sha256(data).hexdigest()
    try:
        lines = apply_mask(screen_lines(data), mask)
    except UnicodeDecodeError:
        return None
    if lines is None:
        return None
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _alnum(ch):
    return ch.isascii() and ch.isalnum()


def derive_mask(runs):
    """The mask over the cells that differ in any of the runs' byte strings, widened to the ASCII letter-and-digit
    run around each; [] when the runs agree. Returns (mask, nonblank) where nonblank is the first run's count of
    non-blank characters."""
    texts = [screen_lines(r) for r in runs]
    nonblank = sum(1 for line in texts[0] for ch in line if ch != " ")
    mask = []
    for i in range(max(len(t) for t in texts)):
        rows = [t[i] if i < len(t) else "" for t in texts]
        width = max(len(r) for r in rows)
        rows = [r.ljust(width) for r in rows]
        hit = [any(r[c] != rows[0][c] for r in rows) for c in range(width)]
        if not any(hit):
            continue
        word = [any(_alnum(r[c]) for r in rows) for c in range(width)]
        marked = list(hit)
        for c in range(width):
            if hit[c] and word[c]:
                lo = c
                while lo > 0 and word[lo - 1]:
                    lo -= 1
                hi = c
                while hi + 1 < width and word[hi + 1]:
                    hi += 1
                for k in range(lo, hi + 1):
                    marked[k] = True
        c = 0
        while c < width:
            if marked[c]:
                d = c
                while d < width and marked[d]:
                    d += 1
                mask.append([i + 1, c, d])
                c = d
            else:
                c += 1
    return mask, nonblank


def mask_cells(mask):
    return sum(last - first for _line, first, last in (mask or []))


# ---- the program, through its command and its files ------------------------------------------------

def clean_env():
    env = dict(os.environ)
    for name in ("AWIG_REGEN", "AWIG_SEED"):        # a golden is never regenerated; the seed is passed, never inherited
        env.pop(name, None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def copy_root(root, target):
    """A copy of the program root that carries no scratch and no bytecode."""
    shutil.copytree(root, target, ignore=shutil.ignore_patterns("scratch", "__pycache__", "*.pyc"))


def root_defect(copy):
    """None when the program's own self-check over the copy is clean, else the refusal text. Run as the
    program's command in a child process: nothing of the installer is imported here."""
    if not os.path.isfile(os.path.join(copy, "prototype", "manifest.json")):
        return "prototype/manifest.json is absent: the program stops at its self-check without it"
    code = ("from prototype import manifest\n"
            "d = manifest.check()\n"
            "print('OK' if d is None else 'DEFECT %s want=%s found=%s' % (d.path, d.want, d.found))\n")
    try:
        p = subprocess.run([sys.executable, "-B", "-c", code], cwd=copy, env=clean_env(), capture_output=True,
                           text=True, timeout=max(WALK_TIMEOUT_S, 60))
    except subprocess.TimeoutExpired:
        return "the program's self-check did not finish"
    out = p.stdout.strip()
    if p.returncode != 0 or not out:
        return "the program's self-check could not run: " + (p.stderr.strip().splitlines() or ["no output"])[-1]
    return None if out == "OK" else "the program's own self-check reports a " + out


def discover(copy):
    """(scenarios, languages, seed_offered) read from the program's `-h`; Refused when it names none."""
    p = subprocess.run([sys.executable, "-B", "-m", "prototype.walk", "-h"], cwd=copy, env=clean_env(),
                       capture_output=True, text=True, timeout=max(WALK_TIMEOUT_S, 60))
    text = " ".join(p.stdout.split())
    scen = re.search(r"--scenario \{([^}]*)\}", text)
    lang = re.search(r"--language \{([^}]*)\}", text)
    if p.returncode != 0 or not scen or not lang:
        raise Refused("the program's -h names no --scenario and --language choices")
    return scen.group(1).split(","), lang.group(1).split(","), re.search(r"--seed\b", text) is not None


def has_next_start(copy, scenario):
    """Whether the scenario file states a power cut (its `practice.power_cut`), which is the walk's second run."""
    try:
        with open(os.path.join(copy, "scenarios", scenario + ".json"), encoding="utf-8") as f:
            return "power_cut" in (json.load(f).get("practice") or {})
    except (OSError, ValueError, AttributeError):
        return False


INDEX_LINE = re.compile(r"^(\d+)\.txt {2}(.*?) {2}\((.*)\)$")


def run_walk(copy, scenario, language, next_start, seed, timeout, tag):
    """One walk of the program on the copy; returns (screens, index, note): screens {step: bytes}, index
    {step: (label, key)}, note a string when the walk failed (empty otherwise). The output folder is removed."""
    out = os.path.join(copy, "scratch", "walk", tag)
    cmd = [sys.executable, "-B", "-m", "prototype.walk", "--scenario", scenario, "--language", language, "--out", out]
    if next_start:
        cmd.append(NEXT)
    if seed:
        cmd += ["--seed", SEED]
    note = ""
    try:
        p = subprocess.run(cmd, cwd=copy, env=clean_env(), capture_output=True, text=True, timeout=timeout or None)
        if p.returncode != 0:
            note = "exit %d: %s" % (p.returncode, (p.stderr.strip().splitlines() or ["no output"])[-1])
    except subprocess.TimeoutExpired:
        note = "no result in %s s" % timeout
    folder = os.path.join(out, scenario)
    screens, index = {}, {}
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            m = re.match(r"^(\d+)\.txt$", name)
            if m:
                with open(os.path.join(folder, name), "rb") as f:
                    screens[m.group(1)] = f.read()
        try:
            with open(os.path.join(folder, "index.txt"), encoding="utf-8") as f:
                for line in f.read().split("\n")[1:]:
                    m = INDEX_LINE.match(line)
                    if m:
                        index[m.group(1)] = (m.group(2), m.group(3))
        except OSError:
            pass
    shutil.rmtree(out, ignore_errors=True)
    return screens, index, note


def golden_table(root):
    """{sha256 of a golden file's bytes: its name}, the first name in sorted order; empty without the folder."""
    table = {}
    folder = os.path.join(root, "tests", "golden")
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                with open(path, "rb") as f:
                    table.setdefault(hashlib.sha256(f.read()).hexdigest(), name)
    return table


def source_head(root):
    """The HEAD of the repository holding the root, or None when it is in none."""
    try:
        p = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    head = p.stdout.strip()
    return head if p.returncode == 0 and re.fullmatch(r"[0-9a-f]{40}", head) else None


def build_tree(root, copy, timeout=None, say=None):
    """The journey tree (a dict) of the program root, walked on the copy. Raises Refused."""
    timeout = WALK_TIMEOUT_S if timeout is None else timeout
    say = say or (lambda _text: None)
    defect = root_defect(copy)
    if defect:
        raise Refused("root refused: " + defect)
    scenarios, languages, seed = discover(copy)
    walks_wanted = []
    for s in scenarios:
        walks_wanted.append((s, False))
        if has_next_start(copy, s):
            walks_wanted.append((s, True))
    walks_wanted = sorted(((s + (NEXT if nx else ""), l, s, nx) for s, nx in walks_wanted for l in languages))
    gold = golden_table(root)
    walks = []
    for name, language, base, nx in walks_wanted:
        runs = []
        for n in range(RUNS):
            if nx:       # the second walk opens the disk the first one left: the first is run again beforehand
                run_walk(copy, base, language, False, seed, timeout, "setup")
            screens, index, note = run_walk(copy, base, language, nx, seed, timeout, "w")
            if not screens:
                raise Refused("walk %s %s yields no screens%s" % (name, language, " (%s)" % note if note else ""))
            if note:
                raise Refused("walk %s %s: %s" % (name, language, note))
            runs.append((screens, index))
        say("%s %s: %d screens" % (name, language, len(runs[0][0])))
        first_screens, first_index = runs[0]
        for screens, index in runs[1:]:
            if sorted(screens) != sorted(first_screens) or index != first_index:
                raise Refused("walk %s %s: three runs do not yield the same steps and labels" % (name, language))
        if set(first_index) != set(first_screens):
            raise Refused("walk %s %s: index.txt and the screen files name different steps" % (name, language))
        steps = []
        for step in sorted(first_screens):
            data = [r[0][step] for r in runs]
            mask, klass, golden = None, "RECORDED", None
            if len(set(data)) > 1:
                if seed:
                    raise Refused("walk %s %s step %s: --seed is offered and passed, and the runs still differ" % (name, language, step))
                try:
                    cells, nonblank = derive_mask(data)
                except UnicodeDecodeError:
                    raise Refused("walk %s %s step %s: a screen is not UTF-8" % (name, language, step))
                if mask_cells(cells) * TENTH > nonblank:
                    raise Refused("walk %s %s step %s: the mask covers %d of %d non-blank cells, over one tenth"
                                  % (name, language, step, mask_cells(cells), nonblank))
                mask = cells
            expected = picture_sha256(data[0], mask)
            if mask is None and expected in gold:
                klass, golden = "INDEPENDENT", gold[expected]
            label, key = first_index[step]
            steps.append({"step": step, "label": label, "key": key, "class": klass,
                          "expected_sha256": expected, "golden": golden, "mask": mask})
        walks.append({"scenario": name, "language": language, "steps": steps})
    with open(os.path.join(root, "prototype", "manifest.json"), "rb") as f:
        fingerprint = hashlib.sha256(f.read()).hexdigest()
    return {"journey_tree": GRAMMAR,
            "pin": {"installer_fingerprint_sha256": fingerprint, "python": platform.python_version(),
                    "source": source_head(root)},
            "walks": walks}


def tree_bytes(tree):
    return (json.dumps(tree, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def counts(tree):
    steps = [s for w in tree["walks"] for s in w["steps"]]
    return {"walks": len(tree["walks"]), "steps": len(steps),
            "INDEPENDENT": sum(1 for s in steps if s["class"] == "INDEPENDENT"),
            "RECORDED": sum(1 for s in steps if s["class"] == "RECORDED"),
            "masked_steps": sum(1 for s in steps if s["mask"]),
            "masked_cells": sum(mask_cells(s["mask"]) for s in steps)}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("usage: export_tree.py INSTALLER_ROOT OUT.json", file=sys.stderr)
        return 2
    root, out = os.path.abspath(argv[0]), argv[1]
    if not os.path.isdir(root):
        print("refused: %s is not a folder" % root, file=sys.stderr)
        return 2
    began = time.time()
    scratch = tempfile.mkdtemp(prefix="journey-export-")
    try:
        copy = os.path.join(scratch, "root")
        copy_root(root, copy)
        tree = build_tree(root, copy, say=lambda text: print(text, flush=True))
    except Refused as why:
        print("refused: %s" % why, file=sys.stderr)
        return 2
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    data = tree_bytes(tree)
    with open(out, "wb") as f:
        f.write(data)
    c = counts(tree)
    print("walks %(walks)d, steps %(steps)d: INDEPENDENT %(INDEPENDENT)d, RECORDED %(RECORDED)d (of which MASKED "
          "%(masked_steps)d steps, %(masked_cells)d cells)" % c)
    print("seconds %.1f" % (time.time() - began))
    print("sha256 %s %s" % (hashlib.sha256(data).hexdigest(), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
