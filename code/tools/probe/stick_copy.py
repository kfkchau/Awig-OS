#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E-PART-SK-1 — THE STICK CARRIES THE LAW OF ITS OWN COMMIT (planning/exec/AWIG-SW6E-PART-SK-1-THE-STICK-CARRIES-THE-LAW-OF-ITS-OWN-COMMIT.md; archi :12632 P-A, :12639 (i), :12643 P-C ruled).
# The ONE chain step of the stick's build (tools/probe/make-stick.sh --shell). It exports the named commit with `git archive` (never the working tree) into a scratch folder OUTSIDE the repository,
# runs the chain's steps 1, 2a, 3 and 4 there in the order and with the flags of planning/method/AWIG-CHAIN-FLAGS.txt (the commit's own copy of that file; a flag is read from it, never typed here),
# then runs the shell's texts maker (experiment/shell/make/make_texts.py) over the copy it made, and keeps the copy and its texts in one folder shaped as the stick's tree wants them
# (experiment/shell/copy/ and experiment/shell/texts/). It also writes the run's own record (the commit, the inputs by sha256, the steps, the copy's files and the one sha256 over the sorted list)
# and `check` refuses a copy whose record names another commit, whose files are not the record's, whose seed is not the commit's own, or whose texts were made over another copy.
# (PART PR-1) It then runs the programs' maker (experiment/shell/make/make_mr_programs.py, its own decider check kept) over THE COPY AND THE TEXTS IT MADE, carries the rows at experiment/shell/programs/, names what they were made over in the record,
# and `check` refuses programs' rows made over another copy (their first id is not the line after the copy and the texts) and a carry without them.
# It opens no block device, installs nothing and writes only under the folder it is given. NOT an attested member. NON-GOAL: no offensive capability. Validate by running and reading. Full declaration: SCOPE-STATEMENT.md.
#
# (SW6E build 1B-2) THE TREE KEEPS NO COPY: ONE PLACE on the host, outside the repository, one folder for each SEED-DIGEST (PLACE below), and ONE FINDER (find): it computes the seed-digest of a commit as make does and gives the made copy
# of that seed, or REFUSES BY NAME with the make command to run. Two commits with one seed have one copy, so the autosync's later commits find the copy of the commit that made it.
# Usage (from anywhere; python3 -I):
#   stick_copy.py make  --commit <rev> [--out <folder>] [--work <folder>]    makes <out>/carry/experiment/shell/{copy,texts,programs}/, <out>/STICK-COPY-RECORD.txt, <out>/STICK-COPY-FILES.sha256; with no --out: THE ONE PLACE, <PLACE>/<seed-digest>/ (--out is for a scratch run)
#   stick_copy.py check --commit <rev> --dir <folder> [--by-seed]             exit 0 the copy is the commit's own (--by-seed: the commit's seed's own, and the folder is named by it); exit 7 REFUSED (the reason named)
#   stick_copy.py find  [--commit <rev>] [--full]                             prints the folder of the made copy of the commit's seed; exit 7 REFUSED by name (no copy; the make command to run); --full: the whole check, by seed, over what it found
#   stick_copy.py place [--commit <rev>]                                      prints the folder where the commit's seed's copy lives (made or not)
# Env:  STICK_COPY_TRACE=1  each chain step runs under an audit hook that lists every file it opens (<work>/trace/<step>.opens): the by-command answer to 'which inputs does the chain read'.
# Exit: 0 made/ok - 2 refused arguments - 4 a step failed - 7 the copy is refused
import fnmatch
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# THE CHAIN'S SEED: the paths of the commit that the chain steps and the texts maker read (A0 of PART SK-1 lists the files each step opens, by command, from the trace of one run).
# src: the founding pack and the rest of the source EXCEPT the old Python part (AWIG-SW6E BUILD 3A PART 2, archi's [A1]: the pathspec :(exclude)src/awigos/kernel; no making step opens a file of it, the seed of the proof holds none); planning/method: the held world, the flags file, the side file and the tables the driver reads;
# the evidence folders are the driver's, the row checker's and the scenario maps' own inputs (the stream copy, the by-reference blobs, the clause and ledger tables, the cases and the cell maps); experiment/shell/make and writer.py are the texts maker's.
CHAIN_SEED = ("src", ":(exclude)src/awigos/kernel", "tools/refound", "tools/constitution", "planning/method",
              "planning/evidence/C9-P5c0-THE-COPIER-WALK-SPIKE", "planning/evidence/AWIG-NF1B1-*", "planning/evidence/AWIG-REFOUND-C1-*",
              "planning/evidence/AWIG-TE1E-*", "planning/evidence/AWIG-LG1-PART-1-*", "planning/evidence/AWIG-REFOUND-R2-*", "planning/evidence/AWIG-REFOUND-C4-*",
              "planning/evidence/AWIG-CC11A-*", "planning/evidence/AWIG-GL1-*", "planning/evidence/AWIG-SV1-PART-2A-*", "planning/evidence/AWIG-AC1-*", "planning/evidence/AWIG-TE1B-*",
              "experiment/shell/make", "experiment/shell/writer.py",
              # (PART PR-1) the programs' maker's own inputs, named by the trace of its step (STICK_COPY_TRACE=1: every file it opens), never typed from memory:
              "experiment/base", "experiment/shell/mr_engine.py", "experiment/asrows", "experiment/shell/mr_specs")
FLAGS_PATH = "planning/method/AWIG-CHAIN-FLAGS.txt"
SIDE_PATH = "planning/method/AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv"
MIN_MEM_MB = 1536                                     # the flags file, step 1: MemAvailable >= 1536 MB read by command first
WAIT_ROUNDS, WAIT_SECONDS = 40, 30
COPY_REL, TEXTS_REL, PROGRAMS_REL = "experiment/shell/copy", "experiment/shell/texts", "experiment/shell/programs"
RECORD_NAME, FILES_NAME = "STICK-COPY-RECORD.txt", "STICK-COPY-FILES.sha256"
SCRIPTS = {"step1": "tools/refound/new_founding.py", "step2": "tools/constitution/born_in_candidate.py",
           "step3": "tools/refound/genesis_order.py", "step4": "tools/refound/oath_row.py",
           "step6": "tools/constitution/declared_in_record.py"}              # (PART SV-1) step 6, the views declared in the record: its line is the flags file's own
# (SW6E build 1A) THE BINDING OF A STEP WORD TO ITS COMMAND: the flags file's MAKING-STEPS line gives the steps and their order; this table gives only how a word names its record entry and its command's
# placeholders. It is not a list of steps: a word the line names that is not bound here is refused (stop (d)), and the run is the line's, in the line's order.
BINDING = {"1": ("step1", "step1"), "2a": ("step2a", "step2"), "3": ("step3", "step3"), "4": ("step4", "step4"), "6": ("step6", "step6")}      # word -> (record name, key of the command in read_flags)
EXIT_REFUSED = 7
PLACE_ENV = "AWIG_MADE_COPIES"
PLACE = os.environ.get(PLACE_ENV) or os.path.join(os.path.expanduser("~"), ".local", "share", "awigos", "made-copies")          # the ONE PLACE of a made copy: on the host, outside the repository, one folder for each seed-digest
KEPT_BESIDE = ("experiment/shell/WRITE-ACTS.tsv",)       # a table that the shell's tests make over THE COPY and keep beside it (build 1B-1): it is not a file of the carry, so the carry's list and its check do not count it


class CopyRefused(Exception):
    """a copy that the stick must not carry, or a step that cannot run: the reason is the message."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def count_lines(path):
    with open(path, "rb") as fh:
        return sum(1 for _ in fh)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def commit_of(rev):
    r = subprocess.run(["git", "-C", ROOT, "rev-parse", "--verify", rev + "^{commit}"], capture_output=True, text=True)
    if r.returncode != 0 or not re.fullmatch("[0-9a-f]{40}", r.stdout.strip()):
        raise CopyRefused("not a commit of this repository: %r" % rev)
    return r.stdout.strip()


def archive(commit, specs, dest):
    """git archive of the commit's own paths into dest (a new folder). The working tree is never read."""
    os.makedirs(dest, exist_ok=True)
    git = subprocess.Popen(["git", "-C", ROOT, "archive", "--format=tar", commit, "--"] + list(specs), stdout=subprocess.PIPE)
    tar = subprocess.run(["tar", "-x", "-C", dest], stdin=git.stdout, capture_output=True)
    git.stdout.close()
    if git.wait() != 0 or tar.returncode != 0:
        raise CopyRefused("git archive of %s failed: %s" % (commit, tar.stderr.decode("utf-8", "replace")[:200]))


def files_list(top):
    """-> sorted [(relative path, sha256)] of every regular file under top (a folder or a tree), the one form of every digest here."""
    out = []
    for dirpath, dirnames, filenames in os.walk(top):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in filenames:
            p = os.path.join(dirpath, name)
            if os.path.isfile(p) and not os.path.islink(p) and not name.endswith((".pyc", ".pyo")):
                out.append((os.path.relpath(p, top).replace(os.sep, "/"), sha256_file(p)))
    out.sort()
    return out


def carried_entries(carry):
    """-> files_list of the carry, less the tables kept beside the copy (KEPT_BESIDE): the one list the record, the files file and the check all name."""
    return [(p, h) for p, h in files_list(carry) if p not in KEPT_BESIDE]


def list_text(entries):
    return "".join("%s  %s\n" % (h, p) for p, h in entries)          # the form `sha256sum` prints, so the guest can recompute it by command


def list_digest(entries):
    return sha256_text(list_text(entries))


def seed_digest(commit):
    """one sha256 over the sorted (sha256, path) list of the commit's own seed, made from git archive into a scratch folder: THE INPUTS OF THE CHAIN, named by one hash."""
    d = tempfile.mkdtemp(prefix="stick-copy-seed-")
    try:
        archive(commit, CHAIN_SEED, d)
        return list_digest(files_list(d))
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- the flags file: the step commands are built from it, never typed

def read_flags(text, tree):
    """-> {'copies': [(source, name, sha256)], 'step1': argv, 'step2': argv, 'step3': argv, 'step4': argv, 'blobs': folder} from the text of the flags file; the argv hold placeholders for the run's folders."""
    out = {}
    out["copies"] = [m.groups() for m in re.finditer(r"^\s*cp (\S+)\s+D/(\S+)\s+(?:md5 [0-9a-f]{32} )?sha256 ([0-9a-f]{64})", text, re.M)]
    if [c[1] for c in out["copies"]] != ["pack-copy.json", "held-copy.jsonl", "stream-copy.txt"]:
        raise CopyRefused("the flags file's step 1a does not name the three input copies in the known order: %s" % [c[1] for c in out["copies"]])
    m = re.findall(r"^\s*FLAGS_DRIVER = (--\S.*?)\s*$", text, re.M)
    if len(m) != 1:
        raise CopyRefused("the flags file holds %d FLAGS_DRIVER lines, not one" % len(m))
    driver = m[0].split()
    for name, script in SCRIPTS.items():
        pat = (r"^\s*(?:1b\s+)?python3 -I %s\b(.*?)(?:\s{2,}\(.*)?$" % re.escape(script))
        found = re.findall(pat, text, re.M)
        if len(found) < 1:
            raise CopyRefused("the flags file holds no command line for %s" % script)
        toks = found[0].replace("<step 4's OUT>", "STEP4OUT").split()          # (PART SV-1) the flags file's step 6 line names step 4's output in words
        if name == "step1":
            toks = [t for t in toks if t != "FLAGS_DRIVER"] + driver
        out[name] = ["-I", script] + toks
    mk = re.findall(r"^MAKING-STEPS ([0-9a-z]+(?: [0-9a-z]+)*)(?:\s+\(.*)?$", text, re.M)          # (SW6E build 1A) the ONE line that names, in order, the steps that MAKE the copy
    if len(mk) != 1:
        raise CopyRefused("the flags file holds %d MAKING-STEPS lines, not one" % len(mk))
    out["making"] = mk[0].split()
    b = re.search(r"(planning/evidence/AWIG-NF1B1-\*/run-flag-on/blobs)", text)
    if not b:
        raise CopyRefused("the flags file names no blobs folder for step 4")
    hits = glob.glob(os.path.join(tree, b.group(1)))
    if len(hits) != 1:
        raise CopyRefused("the blobs folder of step 4 is %d folders in the commit's own tree, not one" % len(hits))
    out["blobs"] = hits[0]
    return out


def mem_available_mb():
    with open("/proc/meminfo") as fh:
        for ln in fh:
            if ln.startswith("MemAvailable:"):
                return int(ln.split()[1]) // 1024
    return 0


WRAP = '''import runpy, subprocess, sys
sys.dont_write_bytecode = True
out, script = sys.argv[1], sys.argv[2]
WRAP_FILE = sys.argv[0]
seen, lists = set(), set()
def hook(event, args):
    if event == "open" and isinstance(args[0], str):
        seen.add(args[0])
    elif event in ("os.listdir", "os.scandir"):          # (SW6E 0A) the folders a step LISTS: their names are a making input
        p = args[0] if args else None
        p = "." if p is None else (p.decode("utf-8", "replace") if isinstance(p, bytes) else p)
        if isinstance(p, str):
            lists.add(p)
sys.addaudithook(hook)
_Popen, kids = subprocess.Popen, [0]
class TracedPopen(_Popen):          # (SW6E 0A, ruling Q1 (b)) a child that a step starts as sys.executable -I runs under this same hook: its reads and listings join the step's trace
    def __init__(self, args, *a, **k):
        if isinstance(args, (list, tuple)) and len(args) >= 3 and args[0] == sys.executable and args[1] == "-I" and str(args[2]).endswith(".py"):
            kids[0] += 1
            args = [sys.executable, "-I", WRAP_FILE, out[:-len(".opens")] + ".child%d.opens" % kids[0], args[2]] + list(args[3:])
        _Popen.__init__(self, args, *a, **k)
subprocess.Popen = TracedPopen
sys.argv = [script] + sys.argv[3:]
try:
    runpy.run_path(script, run_name="__main__")
finally:
    with open(out, "w") as fh:
        fh.write("".join(p + "\\n" for p in sorted(seen)))
    with open(out[:-len(".opens")] + ".lists", "w") as fh:
        fh.write("".join(p + "\\n" for p in sorted(lists)))
'''


def run_step(name, argv, cwd, work, log, record, env=None):
    """one step: waits for memory, runs with `python3 -I`, keeps its output in the work folder, notes its wall time. A step that does not exit 0 stops the make (CopyRefused)."""
    done = os.path.join(work, "steps", name + ".done")
    if os.path.isfile(done):                                               # a resumed make: the step's own folder stands
        if os.environ.get("STICK_COPY_TRACE") != "0" and not os.path.isfile(os.path.join(work, "trace", name + ".lists")):
            raise CopyRefused("step %s of the work folder %s was run before the listing record: remove that folder and make again" % (name, work))
        record.append((name, "resumed", int(read_text(done).strip())))
        return
    for _ in range(WAIT_ROUNDS):
        if mem_available_mb() >= MIN_MEM_MB:
            break
        time.sleep(WAIT_SECONDS)
    if mem_available_mb() < MIN_MEM_MB:
        raise CopyRefused("%s: MemAvailable under %d MB after %d minutes, not started" % (name, MIN_MEM_MB, WAIT_ROUNDS * WAIT_SECONDS // 60))
    e = dict(os.environ)
    e.update(env or {})
    cmd = [sys.executable] + argv
    if os.environ.get("STICK_COPY_TRACE") != "0":          # (1B-2, second sitting) the trace is the KEY of the one place: it runs unless STICK_COPY_TRACE=0                          # the audit hook runs the same script, from the same folder, with the same arguments
        os.makedirs(os.path.join(work, "trace"), exist_ok=True)
        wrap = os.path.join(work, "trace", "wrap.py")
        with open(wrap, "w") as fh:
            fh.write(WRAP)
        cmd = [sys.executable, "-I", wrap, os.path.join(work, "trace", name + ".opens"), os.path.join(cwd, argv[1])] + argv[2:]
    t0 = time.time()
    with open(log, "w") as fh:
        rc = subprocess.run(cmd, cwd=cwd, env=e, stdout=fh, stderr=subprocess.STDOUT).returncode
    wall = int(round(time.time() - t0))
    record.append((name, rc, wall))
    if rc != 0:
        raise CopyRefused("%s exited %d after %d s; its output: %s" % (name, rc, wall, log))
    os.makedirs(os.path.join(work, "steps"), exist_ok=True)
    with open(done, "w") as fh:
        fh.write("%d\n" % wall)


# ---------------------------------------------------------------- the make

def side_counts(side_text, names):
    """-> (rules in the side file, rules found as names of the copy, classes and things in the side file, those found as names of the copy by their name or one kind prefix of it); the copy's names table is the one read."""
    nameset = set(names)
    suffixes = set(n.split(":", 1)[1] for n in names if ":" in n)
    rules, classes = [], {}
    for ln in side_text.split("\n"):
        c = ln.split("\t")
        if len(c) < 4 or ln.startswith("#") or c[0] == "kind":
            continue
        if c[0] == "rule":
            rules.append(c[1])
        elif c[0] in ("thing", "class"):
            classes[(c[2], c[1])] = 1
        elif c[0] == "member":
            classes.setdefault((c[2], c[1]), 1)
    rule_set = sorted(set(rules))
    missing_rules = [r for r in rule_set if r not in nameset]
    missing_classes = [k for k in classes if k[1] not in nameset and k[1] not in suffixes]
    return len(rule_set), len(rule_set) - len(missing_rules), len(classes), len(classes) - len(missing_classes), missing_rules, missing_classes


def first_id(names_path):
    """-> the first id of a names table (its first line's first field), or '' for an empty table."""
    return read_text(names_path).split("\n", 1)[0].split("\t")[0]


def read_names(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return [ln.rstrip("\n").split("\t")[1] for ln in fh if "\t" in ln]


def run_making(order, placeholders, run, steps):
    """runs the steps of the flags file's MAKING-STEPS line in the line's order: run(word, placeholders, env) for each. A word with no binding is refused before any step runs; after the run, the steps recorded are the line's, in its order,
    else CopyRefused (a step the line names and the maker skipped, or one the line does not name)."""
    unbound = [w for w in order if w not in BINDING or w not in placeholders]
    if unbound:
        raise CopyRefused("the flags file's MAKING-STEPS line names a step that the maker cannot run: %s" % unbound)
    for w in order:
        run(w, placeholders[w](), {"PYTHONHASHSEED": "1"} if w == "3" else None)
    ran, want = [x[0] for x in steps], [BINDING[w][0] for w in order]
    if ran != want:
        raise CopyRefused("the steps that ran are %s, the flags file's line names %s" % (ran, want))


def place_of(seed):
    """-> the folder of the made copy of a seed: <PLACE>/<seed-digest>. Made or not."""
    if not re.fullmatch("[0-9a-f]{64}", seed):
        raise CopyRefused("not a seed-digest: %r" % seed)
    return os.path.join(PLACE, seed)


def make(commit, out=None, work=None):
    """-> the record text. Makes <out>/carry/experiment/shell/{copy,texts,programs}/ and the two record files; every step runs in the work folder over the commit's own git archive.
    With no out folder the copy is made in THE ONE PLACE (<PLACE>/<seed-digest>/), its work folder beside it (<seed-digest>.work) and removed when the make ends 0."""
    commit = commit_of(commit)
    if out is None:
        try:                                                                   # (SW6E 0A) THE COPY KEYED TO THE COMMIT STANDS: no step runs
            return read_text(os.path.join(find(commit), RECORD_NAME))
        except CopyRefused:
            pass                                                               # none keyed: the copy is made below
    scratch_work = False
    if out is None:
        out = place_of(seed_digest(commit))
        if not work:
            work, scratch_work = out + ".work", True
    out = os.path.abspath(out)
    work = os.path.abspath(work) if work else os.path.join(out, "work")
    inside = os.path.commonpath([ROOT, out]) == ROOT or os.path.commonpath([ROOT, work]) == ROOT
    if inside:
        raise CopyRefused("the out and work folders must lie outside the repository: %s, %s" % (out, work))
    tree = os.path.join(work, "tree")
    resumed = os.path.isfile(os.path.join(work, "COMMIT"))
    if resumed:
        if read_text(os.path.join(work, "COMMIT")).strip() != commit:
            raise CopyRefused("the work folder holds a run of another commit")
    else:
        if os.path.exists(tree):
            raise CopyRefused("the work folder holds a tree and no commit stamp: %s" % work)
        archive(commit, CHAIN_SEED, tree)
        os.makedirs(os.path.join(work, "D"), exist_ok=True)
        with open(os.path.join(work, "COMMIT"), "w") as fh:
            fh.write(commit + "\n")
    seed = list_digest(files_list(tree))
    flags_text = read_text(os.path.join(tree, FLAGS_PATH))
    fl = read_flags(flags_text, tree)
    D = os.path.join(work, "D")
    inputs = []
    for src, name, want in fl["copies"]:
        dst = os.path.join(D, name)
        if not os.path.isfile(dst):
            shutil.copyfile(os.path.join(tree, src), dst)
        inputs.append((name, sha256_file(dst), src, want))
    run_dir, out2, out3, out4, out6 = (os.path.join(work, n) for n in ("run", "out2", "out3", "out4", "out6"))
    sub = {"D/pack-copy.json": os.path.join(D, "pack-copy.json"), "D/held-copy.jsonl": os.path.join(D, "held-copy.jsonl"), "D/stream-copy.txt": os.path.join(D, "stream-copy.txt"),
           "<RUNDIR>": run_dir}
    logs = os.path.join(work, "logs")
    os.makedirs(logs, exist_ok=True)

    def argv_of(name, **names):
        s = dict(sub)
        s.update(names)
        return fl[name][:2] + [s.get(t, t) for t in fl[name][2:]]

    seed_hashes = dict(files_list(tree))          # the commit's own seed files by sha256, before any step runs
    steps = []
    os.makedirs(os.path.join(work, "steps"), exist_ok=True)
    # (SW6E build 1A) THE STEPS THAT MAKE THE COPY run as the flags file's MAKING-STEPS line names them, in its order; step 6's output is the copy everything after it is made over
    placeholders = {"1": lambda: {}, "2a": lambda: dict(DEFDIR=os.path.join(run_dir, "actor-classes"), OUT=out2), "3": lambda: dict(DIR=out2, OUT=out3),
                    "4": lambda: dict(DIR=out3, OUT=out4, BLOBS=fl["blobs"]), "6": lambda: dict(STEP4OUT=out4, OUTDIR=out6)}
    run_making(fl["making"], placeholders, lambda w, nm, env: run_step(BINDING[w][0], argv_of(BINDING[w][1], **nm), tree, work, os.path.join(logs, BINDING[w][0] + ".log"), steps, env=env), steps)
    # THE READ-BACK (the marked line [A1] of archi :12643): step 2's own check (i), and the side file's own rules and classes read back from the made copy's names table
    checks = read_text(os.path.join(out2, "CHECKS.txt")).split("\n")
    rb = [ln for ln in checks if ln.startswith("(i) READ BACK")]
    if len(rb) != 1 or not rb[0].startswith("(i) READ BACK yes:"):
        raise CopyRefused("step 2's own read-back does not say yes: %s" % rb)
    side_text = read_text(os.path.join(tree, SIDE_PATH))
    names = read_names(os.path.join(out4, "candidate-names.tsv"))
    n_rules, f_rules, n_cls, f_cls, miss_rules, miss_cls = side_counts(side_text, names)
    if miss_rules or miss_cls:
        raise CopyRefused("the side file's rules or classes are not read back from the copy's names table: %d rules missing (%s), %d classes missing (%s)" % (len(miss_rules), miss_rules[:3], len(miss_cls), miss_cls[:3]))
    # THE TEXTS, made again over THIS copy (never carried from another)
    texts_out = os.path.join(work, "texts_out")
    if not os.path.isfile(os.path.join(work, "steps", "texts.done")):
        shutil.rmtree(texts_out, ignore_errors=True)
    run_step("texts", ["-I", "experiment/shell/make/make_texts.py", "--copy", out6, "--out", texts_out], tree, work, os.path.join(logs, "texts.log"), steps)
    # THE PROGRAMS' ROWS (PART PR-1), made over THIS copy and THESE texts (never carried from another); the maker's own decider check is kept (it exits 1 unless every row is ALLOWED)
    programs_out = os.path.join(work, "programs_out")
    if not os.path.isfile(os.path.join(work, "steps", "programs.done")):
        shutil.rmtree(programs_out, ignore_errors=True)
    run_step("programs", ["-I", "experiment/shell/make/make_mr_programs.py", "--copy", out6, "--texts", texts_out, "--asrows", "experiment/asrows",
                          "--specs", "experiment/shell/mr_specs", "--out", programs_out], tree, work, os.path.join(logs, "programs.log"), steps)
    # THE CARRY: the three of the copy, the three of the texts and the three of the programs' rows, at the paths the stick's tree reads
    carry = os.path.join(out, "carry")
    shutil.rmtree(carry, ignore_errors=True)
    for rel, src in ((COPY_REL, out6), (TEXTS_REL, texts_out), (PROGRAMS_REL, programs_out)):
        dst = os.path.join(carry, rel)
        os.makedirs(dst)
        for n in ("candidate-founding.lines", "candidate-names.tsv"):
            shutil.copyfile(os.path.join(src, n), os.path.join(dst, n))
        shutil.copytree(os.path.join(src, "blobs"), os.path.join(dst, "blobs"))
    entries = carried_entries(carry)
    with open(os.path.join(out, FILES_NAME), "w", encoding="utf-8", newline="") as fh:
        fh.write(list_text(entries))
    n_lines = count_lines(os.path.join(carry, COPY_REL, "candidate-founding.lines"))
    s4_lines = count_lines(os.path.join(out4, "candidate-founding.lines"))
    t_lines = count_lines(os.path.join(carry, TEXTS_REL, "candidate-founding.lines"))
    p_lines = count_lines(os.path.join(carry, PROGRAMS_REL, "candidate-founding.lines"))
    p_first = first_id(os.path.join(carry, PROGRAMS_REL, "candidate-names.tsv"))
    rec = ["STICK-COPY-RECORD 2", "commit %s" % commit, "source git-archive of the commit; the working tree is never read",
           "seed-digest %s" % seed, "seed-roots %s" % " ".join(CHAIN_SEED),
           "making-steps %s" % " ".join(fl["making"]),
           "flags-file %s %s" % (sha256_file(os.path.join(tree, FLAGS_PATH)), FLAGS_PATH),
           "side-file %s %s" % (sha256_file(os.path.join(tree, SIDE_PATH)), SIDE_PATH)]
    for name, got, src, want in inputs:
        rec.append("input %s %s %s (flags file: %s)" % (name, got, src, "equal" if got == want else "DIFFERS %s" % want))
    for sname, rc, wall in steps:
        rec.append("step %s exit %s wall %d s" % (sname, 0 if rc == "resumed" else rc, wall) + (" (resumed run)" if rc == "resumed" else ""))
    s6 = [x for x in steps if x[0] == "step6"]
    if not s6:
        raise CopyRefused("the flags file's MAKING-STEPS line names no step 6: the copy would not carry the views' declarations")
    rec += ["step6-exit %d" % (0 if s6[0][1] == "resumed" else s6[0][1]),
            "step6-made-over step4-lines %d added %d" % (s4_lines, n_lines - s4_lines),
            "read-back step 2 %s" % rb[0],
            "read-back copy rules %d of %d, classes and things %d of %d (by the copy's names table)" % (f_rules, n_rules, f_cls, n_cls),
            "copy-lines %d" % n_lines, "texts-lines %d" % t_lines,
            "texts-made-over copy-lines %d" % n_lines,
            "programs-lines %d" % p_lines, "programs-first-id %s" % p_first,
            "programs-made-over copy-lines %d texts-lines %d" % (n_lines, t_lines),
            "files %d" % len(entries), "copy-digest %s" % list_digest(entries)]
    opened = opened_files(work, tree, seed_hashes)
    if not opened:
        raise CopyRefused("the trace of the steps names no file of the commit's seed that the chain opened: the copy has no key")
    rec += ["opened-count %d" % len(opened), "opened-digest %s" % list_digest(opened)] + ["opened-file %s %s" % (h, p) for p, h in opened]
    rec += key_block(commit, work, tree, [FLAGS_PATH, SIDE_PATH] + [src for src, _, _ in fl['copies']])
    text = "\n".join(rec) + "\n"
    with open(os.path.join(out, RECORD_NAME), "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    if scratch_work:
        shutil.rmtree(work, ignore_errors=True)
    return text


# ---------------------------------------------------------------- the key: THE FILES THE CHAIN OPENS (1B-2, second sitting)

def opened_files(work, tree, seed_hashes):
    """-> sorted [(path in the commit, sha256)] of the files of the commit's seed that any step of this make opened (read from the audit trace of each step, <work>/trace/*.opens)."""
    seen = set()
    tdir = os.path.join(work, "trace")
    if os.path.isdir(tdir):
        for n in sorted(os.listdir(tdir)):
            if n.endswith(".opens"):
                for ln in read_text(os.path.join(tdir, n)).split("\n"):
                    q = os.path.normpath(ln if os.path.isabs(ln) else os.path.join(tree, ln)) if ln else ""          # a step runs with the tree as its cwd: an opened path may be relative
                    if q.startswith(tree + os.sep):
                        rel = os.path.relpath(q, tree).replace(os.sep, "/")
                        if rel in seed_hashes:
                            seen.add(rel)
    return sorted((p, seed_hashes[p]) for p in seen)


def opened_of(rec_text):
    """-> [(path, sha256)] from the 'opened-file' lines of a record's text."""
    out = []
    for ln in rec_text.split("\n"):
        if ln.startswith("opened-file "):
            _, h, p = ln.split(" ", 2)
            out.append((p, h))
    return out


def opened_differ(commit, opened):
    """-> the first path in `opened` whose bytes in the commit are not the recorded sha256 (or that the commit no longer holds), else None. One git process reads them all."""
    inp = "".join("%s:%s\n" % (commit, p) for p, _ in opened).encode("utf-8")
    proc = subprocess.run(["git", "-C", ROOT, "cat-file", "--batch"], input=inp, capture_output=True)
    data, pos = proc.stdout, 0
    for p, h in opened:
        nl = data.index(b"\n", pos)
        head = data[pos:nl].decode("utf-8", "replace").split()
        pos = nl + 1
        if len(head) != 3 or head[1] != "blob":
            return p
        size = int(head[2])
        body = data[pos:pos + size]
        pos += size + 1
        if hashlib.sha256(body).hexdigest() != h:
            return p
    return None


# ---------------------------------------------------------------- the key of version 2 (SW6E 0A): every input of the making, each by a digest the commit gives

SEED_POSITIVE = tuple(s for s in CHAIN_SEED if not s.startswith(":(exclude)"))
SEED_EXCLUDE = tuple(s[len(":(exclude)"):] for s in CHAIN_SEED if s.startswith(":(exclude)"))


def spec_names(spec, path):
    """-> True when a pathspec of CHAIN_SEED names the path: a glob by fnmatch (its * runs across folders, as the pathspecs of git do), else the path itself or a folder of it."""
    if any(c in spec for c in "*?["):
        return fnmatch.fnmatchcase(path, spec)
    return path == spec or path.startswith(spec + "/")


def seed_paths(commit):
    """-> the sorted paths of the commit that git archive of CHAIN_SEED holds: the commit's own file list, by the one rule of the seed (a positive spec names it and no :(exclude) spec does)."""
    r = subprocess.run(["git", "-C", ROOT, "ls-tree", "-r", "--name-only", "-z", commit], capture_output=True)
    if r.returncode != 0:
        raise CopyRefused("git could not list the commit %s" % commit[:12])
    return sorted(p for p in r.stdout.decode("utf-8", "replace").split("\0")
                  if p and any(spec_names(s, p) for s in SEED_POSITIVE) and not any(spec_names(s, p) for s in SEED_EXCLUDE))


def names_in(paths, folder):
    """-> the sorted names that the seed holds directly in a folder of the tree ('.' is the top of the tree)."""
    pre = "" if folder == "." else folder + "/"
    return sorted(set(p[len(pre):].split("/", 1)[0] for p in paths if p.startswith(pre)))


def names_digest(names):
    return sha256_text("".join("%s\n" % n for n in names))


def commit_sha256(commit, path):
    """-> the sha256 of a file's bytes in the commit ('absent' when the commit holds no such file)."""
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "blob", "%s:%s" % (commit, path)], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest() if r.returncode == 0 else "absent"


def maker_sha():
    """-> the sha256 of this file: the maker is an input of the making (it sets the flags' argv, the trace and the form of the record)."""
    return sha256_file(os.path.join(HERE, "stick_copy.py"))


def listed_of(work, tree):
    """-> the tree-relative folders that the steps of this make LISTED, read from the .lists traces of the steps and of the children they start ('.' is the tree itself)."""
    seen = set()
    tdir = os.path.join(work, "trace")
    if os.path.isdir(tdir):
        for n in sorted(os.listdir(tdir)):
            if n.endswith(".lists"):
                for ln in read_text(os.path.join(tdir, n)).split("\n"):
                    q = os.path.normpath(ln if os.path.isabs(ln) else os.path.join(tree, ln)) if ln else ""
                    if q == tree or q.startswith(tree + os.sep):
                        seen.add(os.path.relpath(q, tree).replace(os.sep, "/"))
    return sorted(seen)


def key_block(commit, work, tree, inputs):
    """-> the key lines of a version-2 record: each making input by its sha256 in the commit (key-file); each folder the steps listed by the digest of the names the seed holds in it (key-folder); the maker (key-maker). A folder whose names in the tree (less __pycache__) are not the seed's is refused by name: the steps saw another tree than the key holds."""
    paths = seed_paths(commit)
    lines = ["key-file %s %s" % (commit_sha256(commit, p), p) for p in inputs]
    for F in listed_of(work, tree):
        here = os.path.join(tree, "" if F == "." else F)
        held = sorted(n for n in os.listdir(here) if n != "__pycache__") if os.path.isdir(here) else []
        names = names_in(paths, F)
        if held != names:
            raise CopyRefused("the chain listed %s, whose names in the tree are not the seed's: %d against %d; the key cannot hold it" % (F, len(held), len(names)))
        lines.append("key-folder %s %s" % (names_digest(names), F))
    lines.append("key-maker %s" % maker_sha())
    return lines


def key_of(rec_text):
    """-> (the key-file pairs [(path, sha256)], the key-folder pairs [(folder, digest)], the key-maker value or None) of a record's text."""
    files, folders, maker = [], [], None
    for ln in rec_text.split("\n"):
        if ln.startswith("key-file "):
            _, h, p = ln.split(" ", 2)
            files.append((p, h))
        elif ln.startswith("key-folder "):
            _, h, p = ln.split(" ", 2)
            folders.append((p, h))
        elif ln.startswith("key-maker "):
            maker = ln.split(" ", 1)[1]
    return files, folders, maker


def key_refusal(commit, folder):
    """-> None when the made copy in the folder is keyed to the commit, else the reason, named. The key of version 2 holds the files the steps opened, the making inputs (the flags file, the side file, the copy sources), the folders the steps listed (by the names the seed holds in them) and the maker. A version-1 record holds the opened files alone and is refused by name: make it once."""
    rec_path = os.path.join(folder, RECORD_NAME)
    if not os.path.isfile(rec_path):
        return "the folder holds no record"
    text = read_text(rec_path)
    opened = opened_of(text)
    if not opened:
        return "its record names no file that the chain opened (a record made before the key)"
    version = read_record(rec_path).get("STICK-COPY-RECORD")
    if version != "2":
        return "the copy in %s is record version %s, whose key holds the opened files alone" % (os.path.basename(folder), version)
    bad = opened_differ(commit, opened)
    if bad is not None:
        return "a file that the chain opened differs in the commit: %s" % bad
    files, folders, maker = key_of(text)
    if not files or maker is None:
        return "its record holds no key of the making inputs or of the maker"
    bad = opened_differ(commit, files)
    if bad is not None:
        return "a file the making reads differs in the commit: %s" % bad
    paths = seed_paths(commit)
    for F, digest in folders:
        if names_digest(names_in(paths, F)) != digest:
            return "a folder the chain lists differs in the commit: %s" % F
    if maker != maker_sha():
        return "the maker stick_copy.py differs from the one that made the copy"
    return None


# ---------------------------------------------------------------- the finder: ONE FUNCTION gives the made copy whose opened files the tree still holds

def find(commit="HEAD", full=False):
    """-> the folder of the made copy that the commit's tree keeps the key of: a folder of the one place whose record's opened files (the files the chain opened when it made the copy) are byte-equal in the commit. An edit of a file
    the chain opens re-keys; an edit of one it does not open does not. CopyRefused BY NAME (the first differing file of the newest copy, and the make command) when none is keyed to the commit. full=True runs check (by key) as well."""
    commit = commit_of(commit)
    folders = []
    if os.path.isdir(PLACE):
        for n in os.listdir(PLACE):
            f = os.path.join(PLACE, n)
            if re.fullmatch("[0-9a-f]{64}", n) and os.path.isfile(os.path.join(f, RECORD_NAME)):
                folders.append((os.path.getmtime(os.path.join(f, RECORD_NAME)), f))
    why = "no made copy stands in the one place (%s)" % PLACE
    for _, f in sorted(folders, reverse=True):
        r = key_refusal(commit, f)
        if r is None:
            rec = read_record(os.path.join(f, RECORD_NAME))
            if not os.path.isfile(os.path.join(f, FILES_NAME)) or not os.path.isdir(os.path.join(f, "carry", COPY_REL)) or os.path.basename(f) != rec.get("seed-digest"):
                continue
            if full:
                check(commit, f, by_seed=True)
            return f
        if why.startswith("no made copy stands"):
            why = "the newest made copy (%s) is not keyed to this commit: %s" % (os.path.basename(f)[:16], r)
    raise CopyRefused("no made copy of commit %s is keyed in the one place: %s. Make it once: python3 -I %s make --commit %s" % (commit[:12], why, os.path.join(HERE, "stick_copy.py"), commit[:12]))


def shell_dir(folder):
    """-> the folder that holds copy/, texts/ and programs/ side by side, in a made copy's folder: where the shell reads them and where a table made over the copy is kept."""
    return os.path.join(folder, "carry", "experiment", "shell")


def copy_path(commit="HEAD"):
    """-> the copy folder that a reader of the tree takes: the folder that AWIG_SHELL_COPY names where it is set, else the finder's."""
    env = os.environ.get("AWIG_SHELL_COPY")
    return env if env else os.path.join(shell_dir(find(commit)), "copy")


# ---------------------------------------------------------------- the check: the build's own refusal

def read_record(path):
    rec = {}
    with open(path, encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            k, _, v = ln.partition(" ")
            if k and k not in rec:
                rec[k] = v
    return rec


def check(commit, folder, seed=None, by_seed=False):
    """-> the record's fields when the copy in the folder is the commit's own; else CopyRefused with the reason. THE REFUSALS, each by name:
    a record that names another commit; a seed that is not the commit's own git archive (a copy made from a working tree); a file that is not the record's, or one more or one less;
    a record whose digest is not the list's; a texts folder whose rows do not begin after the last row of THIS copy (made over another copy).
    by_seed (the one place): the record may name an earlier commit of the same seed, and the folder must be NAMED by the record's seed-digest."""
    commit = commit_of(commit)
    rec_path, files_path = os.path.join(folder, RECORD_NAME), os.path.join(folder, FILES_NAME)
    if not (os.path.isfile(rec_path) and os.path.isfile(files_path)):
        raise CopyRefused("the folder holds no record of the copy: %s" % folder)
    rec = read_record(rec_path)
    if rec.get("commit") != commit and not by_seed:
        raise CopyRefused("the copy's record names another commit: %s, the build's commit is %s" % (rec.get("commit"), commit))
    if rec.get("source", "").split(" ")[0] != "git-archive":
        raise CopyRefused("the copy's record does not say that it was made from git archive of the commit")
    if by_seed:          # (1B-2, second sitting) the one place's copy is keyed by the files its chain opened, not by the whole seed
        why = key_refusal(commit, folder)
        if why:
            raise CopyRefused("the copy is not keyed to the commit: %s" % why)
    want_seed = seed if seed is not None else (rec.get("seed-digest") if by_seed else seed_digest(commit))
    if rec.get("seed-digest") != want_seed:
        raise CopyRefused("the copy was made from a seed that is not the commit's own git archive (the record's %s, the commit's %s): a working tree is not a commit" % (rec.get("seed-digest"), want_seed))
    if by_seed and os.path.basename(os.path.abspath(folder)) != rec.get("seed-digest"):
        raise CopyRefused("the folder is named %s, the record's seed-digest is %s: a copy in the one place is named by its seed" % (os.path.basename(os.path.abspath(folder)), rec.get("seed-digest")))
    for rel in (COPY_REL, TEXTS_REL, PROGRAMS_REL):                                  # (PART PR-1) a carry without the programs' rows is refused, by name, before the list is read
        for n in ("candidate-founding.lines", "candidate-names.tsv"):
            if not os.path.isfile(os.path.join(folder, "carry", rel, n)):
                raise CopyRefused("the carry holds no %s/%s (the programs' rows are carried as the copy and the texts are)" % (rel, n))
    entries = carried_entries(os.path.join(folder, "carry"))
    listed = read_text(files_path)
    if list_text(entries) != listed:
        have = dict((p, h) for p, h in entries)
        want = dict((ln.split("  ", 1)[1], ln.split("  ", 1)[0]) for ln in listed.split("\n") if ln)
        diff = sorted(set(p for p in set(have) | set(want) if have.get(p) != want.get(p)))
        raise CopyRefused("the carried files are not the record's list: %d differ, first %s" % (len(diff), diff[:3]))
    if rec.get("copy-digest") != list_digest(entries) or rec.get("files") != str(len(entries)):
        raise CopyRefused("the record's copy digest is not the digest of the carried list")
    lines = os.path.join(folder, "carry", COPY_REL, "candidate-founding.lines")
    n = count_lines(lines)
    if rec.get("copy-lines") != str(n) or rec.get("texts-made-over") != "copy-lines %d" % n:
        raise CopyRefused("the texts were made over a copy of %s lines, this copy holds %d" % (rec.get("texts-made-over"), n))
    first = first_id(os.path.join(folder, "carry", TEXTS_REL, "candidate-names.tsv"))
    if first != _id_text(n + 1):
        raise CopyRefused("the texts' first thing does not name line %d of the texts' own rows (a texts folder made over another copy)" % (n + 1))
    t = count_lines(os.path.join(folder, "carry", TEXTS_REL, "candidate-founding.lines"))
    if rec.get("programs-made-over") != "copy-lines %d texts-lines %d" % (n, t) or rec.get("texts-lines") != str(t):
        raise CopyRefused("the programs' rows were made over %r, this copy and its texts hold copy-lines %d texts-lines %d" % (rec.get("programs-made-over"), n, t))
    pfirst = first_id(os.path.join(folder, "carry", PROGRAMS_REL, "candidate-names.tsv"))
    if pfirst != _id_text(n + t + 1) or rec.get("programs-first-id") != pfirst:
        raise CopyRefused("the programs' first thing does not name line %d (the line after the copy and the texts): a programs' folder made over another copy" % (n + t + 1))
    # (PART SV-1) the copy is step 6's output: the record names step 6 (exit 0) and the lines it was made over, and those lines and the lines step 6 added are the copy's own lines
    if rec.get("step6-exit") != "0":
        raise CopyRefused("the copy's record names no step 6 (exit 0): the views' declarations are not in this copy")
    m6 = re.fullmatch(r"step4-lines (\d+) added (\d+)", rec.get("step6-made-over", ""))
    if not m6 or int(m6.group(1)) + int(m6.group(2)) != n or int(m6.group(2)) < 1:
        raise CopyRefused("the record's step 6 was made over %r, this copy holds %d lines: the carried copy is not step 6's output" % (rec.get("step6-made-over"), n))
    return rec


def _id_text(n):
    sys.path.insert(0, ROOT)
    try:
        from tools.refound import line_form
    finally:
        sys.path.remove(ROOT)
    return line_form.id_text(n)


def main(argv):
    if len(argv) < 1 or argv[0] not in ("make", "check", "find", "place"):
        print("usage: stick_copy.py make --commit <rev> [--out <folder>] [--work <folder>] | check --commit <rev> --dir <folder> [--by-seed] | find [--commit <rev>] [--full] | place [--commit <rev>]", file=sys.stderr)
        return 2
    args = {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--commit", "--out", "--work", "--dir"):
            try:
                args[a[2:]] = next(it)
            except StopIteration:
                print("REFUSED: %s needs a value" % a, file=sys.stderr)
                return 2
        elif a in ("--by-seed", "--full"):
            args[a[2:]] = True
        else:
            print("REFUSED: unknown argument %s" % a, file=sys.stderr)
            return 2
    try:
        if argv[0] == "make":
            if "commit" not in args:
                print("REFUSED: make needs --commit", file=sys.stderr)
                return 2
            text = make(args["commit"], args.get("out"), args.get("work"))
            sys.stdout.write(text)
        elif argv[0] == "check":
            if "commit" not in args or "dir" not in args:
                print("REFUSED: check needs --commit and --dir", file=sys.stderr)
                return 2
            rec = check(args["commit"], args["dir"], by_seed=bool(args.get("by-seed")))
            print("COPY-OK: commit=%s copy-digest=%s files=%s copy-lines=%s" % (rec["commit"], rec["copy-digest"], rec["files"], rec["copy-lines"]))
        elif argv[0] == "find":
            print(find(args.get("commit", "HEAD"), full=bool(args.get("full"))))
        else:
            print(place_of(seed_digest(commit_of(args.get("commit", "HEAD")))))
    except CopyRefused as e:
        print("REFUSED (the copy): %s" % e, file=sys.stderr)
        return 4 if argv[0] == "make" else EXIT_REFUSED
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
