#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E-B1A — THE START ON THE HOST: lays the stick's tree as tools/probe/make-stick.sh lays it for the guest (its SHELL_TREE_LIST and its NOT_CARRIED, read from the commit's own make-stick.sh, plus ONE stamp,
# the store-folder file and the carry of a made copy) in a scratch folder on the host, starts the shell there and exits 0 only when its five asks hold. It never touches the repository's files (the tree keeps no copy, texts or programs), no shell test, no lab; it writes only under its work folder (outside the repository). NON-GOAL: no offensive capability. Validate by running and reading.
#
# Usage (python3 -I):   stick_start.py --commit <rev> [--made <folder of one stick_copy.py make; none: the finder's, the one place's copy of the commit's seed>] [--work <folder>] [--keep] [--view NAME]
# THE FIVE ASKS:  1 a view SHOWN (the reader's rows printed) · 2 each program's example line through 'run' with no fault line · 3 one CREATE-OP write of 3 rows
#                 4 its repeat refused by form · 5 the word 'may' with its counts.
# Exit: 0 all five hold - 2 refused arguments - 4 an ask does not hold (named) - 5 the shell did not end 0 or the tree could not be laid
import fnmatch
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MAKE_STICK = "tools/probe/make-stick.sh"
MAKER = "experiment/shell/make/make_mr_programs.py"
DATA = "experiment/kit/PROGRAMS.tsv"          # the older road: the data file of the programs that stand on no rows
STAMP = "STICK-STAMP"
COPY_REL, TEXTS_REL, PROGRAMS_REL = "experiment/shell/copy", "experiment/shell/texts", "experiment/shell/programs"
DEFAULT_VIEW = "1.1.2"
NEW_OP = "STARTTOOL-OP"
FAULT = re.compile(r"fault|Traceback|REFUSED|no programs rows|Error")
SESSION_SECONDS = 3000
ASKS = ("view shown", "programs run", "CREATE-OP write", "repeat refused", "may counts")


class StartRefused(Exception):
    """the tree cannot be laid or the arguments are refused: the reason is the message."""


def git(*args, binary=False):
    r = subprocess.run(["git", "-C", ROOT] + list(args), capture_output=True)
    if r.returncode != 0:
        raise StartRefused("git %s failed: %s" % (" ".join(args[:2]), r.stderr.decode("utf-8", "replace")[:200]))
    return r.stdout if binary else r.stdout.decode("utf-8")


def commit_of(rev):
    out = git("rev-parse", "--verify", rev + "^{commit}").strip()
    if not re.fullmatch("[0-9a-f]{40}", out):
        raise StartRefused("not a commit of this repository: %r" % rev)
    return out


def list_of(commit):
    """-> (the entries of SHELL_TREE_LIST, the paths the tree does not carry, the store file's path) read from the commit's own make-stick.sh: no list of this tool's own."""
    text = git("show", "%s:%s" % (commit, MAKE_STICK))
    m = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.M | re.S)
    n = re.search(r"^NOT_CARRIED = \((.*?)\)", text, re.M)
    s = re.search(r'^SHELL_STORE_PATH="([^"]+)"', text, re.M)
    if not (m and n and s):
        raise StartRefused("make-stick.sh of the commit names no tree list, no not-carried paths or no store file")
    return m.group(1).replace("\\\n", " ").split(), tuple(re.findall(r'"([^"]+)"', n.group(1))), s.group(1)


def expand(entries, commit, not_carried):
    """-> the sorted files of the commit that the list names (a folder with a trailing slash, a name with a * in its last part, or a file), without the copy, texts and programs folders of the commit (the carry replaces them)."""
    tracked = git("ls-tree", "-r", "--name-only", commit).split("\n")
    out = set()
    for ent in entries:
        if ent.rstrip("/") in (COPY_REL, TEXTS_REL, PROGRAMS_REL):          # (BUILD 1B-2) the tree keeps no copy: these three folders are the carry's, laid by lay() from the made copy
            continue
        if ent.endswith("/"):
            found = [p for p in tracked if p.startswith(ent)]
        elif "*" in ent:
            top, pat = os.path.split(ent)
            found = [p for p in tracked if os.path.dirname(p) == top and fnmatch.fnmatchcase(os.path.basename(p), pat)]
        else:
            found = [ent] if ent in tracked else []
        if not found:
            raise StartRefused("the list names nothing in the commit: %s" % ent)
        out.update(found)
    keep = sorted(p for p in out if not p.startswith((COPY_REL + "/", TEXTS_REL + "/", PROGRAMS_REL + "/")) and not p.startswith(not_carried))
    return keep


def lay(made, commit, tree, store):
    """lays the tree of the stick in tree: the commit's own files by git archive, the made copy's carry, the stamp, the store-folder file. -> the number of files from the commit."""
    entries, not_carried, store_path = list_of(commit)
    files = expand(entries, commit, not_carried)
    os.makedirs(tree)
    g = subprocess.Popen(["git", "-C", ROOT, "archive", "--format=tar", commit, "--"] + files, stdout=subprocess.PIPE)
    t = subprocess.run(["tar", "-x", "-C", tree], stdin=g.stdout, capture_output=True)
    g.stdout.close()
    if g.wait() != 0 or t.returncode != 0:
        raise StartRefused("git archive of the tree's files failed")
    carry = os.path.join(made, "carry")
    for rel in (COPY_REL, TEXTS_REL, PROGRAMS_REL):
        if not os.path.isfile(os.path.join(carry, rel, "candidate-founding.lines")):
            raise StartRefused("the made copy carries no %s" % rel)
    shutil.copytree(os.path.join(carry, "experiment"), os.path.join(tree, "experiment"), dirs_exist_ok=True, ignore=shutil.ignore_patterns("WRITE-ACTS.tsv"))          # a table kept beside the copy is not carried
    os.makedirs(store, exist_ok=True)
    with open(os.path.join(tree, store_path), "w", newline="") as fh:
        fh.write(store + "\n")
    with open(os.path.join(tree, STAMP), "w", newline="") as fh:
        fh.write(commit + "\n")
    return len(files)


def programs_of(commit):
    """-> [(program name, its example line)] of the commit: the maker's own table (the table the programs' rows are made from), then each program of the data file of the older road (experiment/kit/PROGRAMS.tsv of the same commit) that the maker's table does not hold: the clock, which stands on no rows (BUILD 1B-1: the sitting runs every program the shell lists, 40 of them, never the maker's 39 alone)."""
    src = git("show", "%s:%s" % (commit, MAKER))
    block = src[src.index("ALL_PROGRAMS = ["):]
    block = block[:block.index("\n]\n")]
    made = re.findall(r'\("([^"]+)", "[^"]*", "([^"]*)"\)', block)
    held = set(n for n, _ in made)
    older = []
    for ln in git("show", "%s:%s" % (commit, DATA)).split("\n"):
        cells = ln.split("\t")
        if len(cells) == 5 and not ln.startswith("#") and cells[0] not in held:
            older.append((cells[0], cells[4]))
    return made + older


def shell(tree, lines):
    r = subprocess.run([sys.executable, "-I", "experiment/shell/shell.py", COPY_REL], cwd=tree, input="\n".join(lines) + "\n", capture_output=True, text=True, timeout=SESSION_SECONDS)
    return r.returncode, r.stdout, r.stderr


def blocks(out):
    """-> {typed line: [its answer lines]} of one shell session's output (each typed line is echoed as '> LINE'; a line typed twice keeps both, in order, as LINE, LINE#2)."""
    res, cur, seen = {}, None, {}
    for ln in out.split("\n"):
        if ln.startswith("> "):
            key = ln[2:]
            seen[key] = seen.get(key, 0) + 1
            cur = key if seen[key] == 1 else "%s#%d" % (key, seen[key])
            res[cur] = []
        elif cur is not None:
            res[cur].append(ln)
    for v in res.values():
        while v and not v[-1].strip():
            v.pop()
    return res


def judge(view, first, again, may, may_err, program_blocks):
    """-> ([(ask, held, what it saw)]) from the answers of the asks; a pure function of the text, so a plant can be shown to red."""
    res = []
    v = "\n".join(view)
    rows = [x for x in view if x.startswith("  ") and "\t" in x]
    res.append((ASKS[0], "ALLOWED" in view[:2] and "  reader:" in v and len(rows) >= 1, "%d rows printed" % len(rows)))
    bad = [(n, [x for x in b if FAULT.search(x)][:1] or ["no answer"]) for n, b in program_blocks if not any(x.strip() for x in b) or any(FAULT.search(x) for x in b)]
    res.append((ASKS[1], bool(program_blocks) and not bad, "%d programs run, %d with a fault line %s" % (len(program_blocks), len(bad), bad[:2])))
    w = [x for x in first if re.match(r"\s+wrote:\s+3 rows at lines ", x)]
    res.append((ASKS[2], bool(first) and first[0] == "ALLOWED" and len(w) == 1, w[0].strip() if w else "no 'wrote: 3 rows' line"))
    f = [x for x in again if x.strip().startswith("cite:") and "form:" in x]
    res.append((ASKS[3], bool(again) and again[0] == "REFUSED" and len(f) == 1, f[0].strip() if f else "not refused by form"))
    ops = [x for x in may if re.match(r"  \S+  e\.g\.  ", x)]
    cnt = re.search(r"asking the gate for the operations:\s+(\d+)", may_err)
    res.append((ASKS[4], len(ops) >= 1 and bool(cnt) and int(cnt.group(1)) >= len(ops), "%d operations listed of %s asked" % (len(ops), cnt.group(1) if cnt else "no count")))
    return res


def start(made, commit, work, view=DEFAULT_VIEW):
    """-> (exit code, report lines). The tree is laid in work/tree; the shell runs once: the four asks, then every program's example line, in one sitting."""
    commit = commit_of(commit)
    tree, store = os.path.join(work, "tree"), os.path.join(work, "store")
    n = lay(made, commit, tree, store)
    rep = ["TREE laid: %d files of commit %s plus the carry of %s, stamp and store folder %s" % (n, commit[:12], made, store)]
    progs = programs_of(commit)
    op = "CREATE-OP %s %s" % (NEW_OP, NEW_OP)
    # ONE sitting: the shell's start writes its attestation into the store folder once, so a second sitting over one folder is refused by the start itself
    rc1, out1, err1 = shell(tree, ["view " + view, op, op, "may"] + ["run %s %s" % (nm, ex) for nm, ex in progs] + ["end"])
    rep.append("SHELL exit: %d" % rc1)
    if rc1 != 0:
        return 5, rep + ["the shell did not end 0: " + (out1[-300:] + err1[-300:]).replace("\n", " / ")]
    b1 = blocks(out1)
    pb = [(nm, b1.get("run %s %s" % (nm, ex), [])) for nm, ex in progs]
    res = judge(b1.get("view " + view, []), b1.get(op, []), b1.get(op + "#2", []), b1.get("may", []), err1, pb)
    for i, (ask, held, saw) in enumerate(res, 1):
        rep.append("ASK %d %s: %s (%s)" % (i, ask, "HOLDS" if held else "FAILS", saw))
    return (0 if all(h for _, h, _ in res) else 4), rep


def main(argv):
    args, keep = {}, False
    it = iter(argv)
    for a in it:
        if a == "--keep":
            keep = True
        elif a in ("--made", "--commit", "--work", "--view"):
            try:
                args[a[2:]] = next(it)
            except StopIteration:
                print("REFUSED: %s needs a value" % a, file=sys.stderr)
                return 2
        else:
            print("REFUSED: unknown argument %s" % a, file=sys.stderr)
            return 2
    if "commit" not in args:
        print("usage: stick_start.py --commit <rev> [--made <folder of one stick_copy.py make>] [--work <folder>] [--keep] [--view NAME]          (no --made: the finder's folder, the one place's copy of the commit's seed)", file=sys.stderr)
        return 2
    if "made" in args:
        made = os.path.abspath(args["made"])
    else:
        sys.path.insert(0, HERE)
        import stick_copy
        try:
            made = stick_copy.find(args["commit"])
        except stick_copy.CopyRefused as e:
            print("REFUSED (the start): %s" % e, file=sys.stderr)
            return 5
    work = os.path.abspath(args["work"]) if "work" in args else tempfile.mkdtemp(prefix="stick-start-")
    if os.path.commonpath([ROOT, work]) == ROOT:
        print("REFUSED: the work folder must lie outside the repository: %s" % work, file=sys.stderr)
        return 2
    if "work" in args and os.path.exists(work) and os.listdir(work):
        print("REFUSED: the work folder is not empty: %s" % work, file=sys.stderr)
        return 2
    os.makedirs(work, exist_ok=True)
    try:
        rc, rep = start(made, args["commit"], work, args.get("view", DEFAULT_VIEW))
    except (StartRefused, subprocess.TimeoutExpired) as e:
        print("REFUSED (the start): %s" % e, file=sys.stderr)
        rc, rep = 5, []
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)
    print("\n".join(rep))
    print("START %s (exit %d)" % ("OK: the five asks hold" if rc == 0 else "REFUSED", rc))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
