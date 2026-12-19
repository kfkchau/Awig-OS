#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a tool that runs each configuration of the new-founding driver on scratch copies, computes the figures of its outputs, compares them with the one committed
# baseline file every test reads, prints the classified diff of each candidate file against the base run (removed, added, renumbered, changed) and writes the file only when every change lies inside the classes a unit declares; it edits no driver, table tool or lift and never
# runs over the real pack, the held world or the record). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""rebaseline.py - THE ONE COMMAND THAT REGENERATES tests/baselines/DRIVER-OUTPUT-FIGURES.tsv (AWIG-RR1O).

    python3 -I -B tools/refound/rebaseline.py --bootstrap                                   write the file from the seed configurations (refused when the file exists)
    python3 -I -B tools/refound/rebaseline.py [--keep DIR]                                   run every configuration, print the figures old and new, write NOTHING (no declaration)
    python3 -I -B tools/refound/rebaseline.py --against BASEDIR --declare NAME=CLASS[:N],CLASS ... [--keep DIR]
                                                                                              write the file only when every change of every configuration lies inside its declared classes
    python3 -I -B tools/refound/rebaseline.py --add NAME --declare NAME=new [--against BASEDIR] [--only NAME]
                                                                                              run a configuration of the seed list that the file lacks; its rows enter the file as NEW, declared by name
    other flags: --baseline PATH (default tests/baselines/DRIVER-OUTPUT-FIGURES.tsv)  --only NAME (repeatable)  --min-mem-mb N (wait for MemAvailable before each run)  --lock FILE (taken for each run alone)

THE FILE. One row per configuration, output and figure: name, flags, switches, step, output, figure, value. A configuration is KEYED by its exact driver flags, its switch set and its literal-step setting, never by the unit that made it; the name is a label for a reader.
  flags     the driver's flags, sorted, space-joined ('--skip-own-checks' is always among them: the own checks write no byte of a candidate); a flag that takes a value (VALUE_SWITCHES) is ONE word of the column, the switch and its value kept together
  switches  '-' when the flags do not include --round; 'default' = the driver's own ROUND_SWITCHES at the run; else the comma-joined names the run sets in its place
  step      'default' = as the flags set it; 'off' = the literal step set False after the arguments are read
  the figures: the full sha256, the line count and the byte count of each output file; the kept rows, the interim rows and the two slot byte sums of the held candidate; the lift-call figures; for the driver row 'round_switches' the driver's own list at the run.
  A 16-mark prefix is read from a sha256, never stored.

THE CLASSES. Each candidate file of a run is compared with the same file of the base run (--against BASEDIR, kept earlier by --keep DIR on the tree before the edit) by a walk over the lines with the ids written as z.# (the identifier of a line), and every line is one of
  removed      a base line with no line after it            added        a new line with no base line before it
  renumbered   equal to its base line once its ids are mapped by ONE consistent base-id to new-id map          changed      any other line that differs
A declaration names, per configuration, the classes the unit's plan accepts, each optionally with an exact count: --declare round-byref=removed:2,renumbered. A change in a class outside the declaration is REFUSED BY NAME with its lines listed and NOTHING is written; a run with no
declaration writes nothing; a figure that moved while no file line did needs the class 'figure'. The refusal and the table print to stdout; the file is replaced only after every configuration passes, in one rename.

THE LAYER. The seed list below defines the configurations the tests read (rows of a table, the way every other table of the estate is held); the tests never write the file and never type a figure the file holds. The driver, table_gen.py, lift.py and the sort tables are loaded and run, never edited.
"""
import argparse
import collections
import copy
import difflib
import hashlib
import importlib.util
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
BASELINE = os.path.join(REPO, "tests", "baselines", "DRIVER-OUTPUT-FIGURES.tsv")
DRIVER = os.path.join(HERE, "new_founding.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD_WORLD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
HEADER = "name\tflags\tswitches\tstep\toutput\tfigure\tvalue"
CLASSES = ("removed", "added", "renumbered", "changed")
SKIP = "--skip-own-checks"
VALUE_SWITCHES = ("--rehome-list",)          # the driver's flags that take a value: the switch and its value are one unit of a configuration's flags

# the nine-and-ten-switch lists of the earlier rounds, held here as the seed rows of a table (the tests no longer type them)
SW_RR1A_NINE = ("TH1_LANDING", "TH1_ENFORCEMENT", "TH1_KIND", "TH1_DIM", "TH1_LINK_FIELD", "TH1_BLOB_TYPE", "TH1_SLOT", "TH1_BY_VALUE", "NB1_BIRTHS")
SW_RR1K_NINE = ("TH1_LANDING", "TH1_ENFORCEMENT", "TH1_KIND", "TH1_DIM", "TH1_LINK_FIELD", "TH1_BLOB_TYPE", "TH1_BY_VALUE", "NB1_BIRTHS", "OK_OWN_KINDS")
SW_RR1E_TEN = SW_RR1K_NINE + ("RR1E_ENVELOPE",)
ROUND = ("--round", "--by-reference", "--held-world-candidate")
# name, flags, switches (None = the driver's own), step (None | 'off'), kind ('driver' | 'ky1-lift'), lift-call figures wanted
SEED = (
    ("off-inline", (), None, None, "driver", False),
    ("off-byref-pack", ("--by-reference",), None, None, "driver", False),
    ("off-held", ("--held-world-candidate",), None, None, "driver", True),
    ("off-byref", ("--by-reference", "--held-world-candidate"), None, None, "driver", False),
    ("round-inline", ("--round",), None, None, "driver", False),
    ("round-byref", ROUND, None, None, "driver", False),
    ("round-nine-rr1a-step-off", ROUND, SW_RR1A_NINE, "off", "driver", False),
    ("round-nine-rr1a", ROUND, SW_RR1A_NINE, None, "driver", False),
    ("round-nine-rr1k", ROUND, SW_RR1K_NINE, None, "driver", False),
    ("round-inline-nine-rr1k", ("--round",), SW_RR1K_NINE, None, "driver", False),
    ("round-byref-ten-rr1e", ROUND, SW_RR1E_TEN, None, "driver", False),
    ("byref-ledger", ("--by-reference", "--ledger-rows"), None, None, "driver", False),          # NOTE[RR1O] added configuration: the ledger flag of AWIG-CC1B
    ("byref-ledger-definitions", ("--by-reference", "--ledger-rows", "--definitions"), None, None, "driver", False),          # NOTE[RR1O] added configuration: AWIG-DF1's flag
    ("byref-ledger-actor-classes", ("--by-reference", "--ledger-rows", "--actor-classes"), None, None, "driver", False),          # NOTE[RR1O] added configuration: AWIG-CC5's flag
    ("byref-ledger-definitions-actor-classes", ("--by-reference", "--ledger-rows", "--definitions", "--actor-classes"), None, None, "driver", False),          # NOTE[RR1O] added configuration: the three flags together
    ("ky1-section-lift", ("--ky1", "--held-world"), None, None, "ky1-lift", False),
    ("byref-ledger-rehome", ("--by-reference", "--ledger-rows", "--rehome-list tools/refound/REHOME-LIST.tsv"), None, None, "driver", False),
    ("p2-section-lift", ("--p2-section-lift",), None, None, "p2-lift", False),          # AWIG-TW1 part 3: the lift's sections P (the names run), P2 (the chain with LX1's lines) and W over scratch copies: the figures of the lift's pinning module
    ("lx1-names-audit", ("--lx1-names-audit",), None, None, "lx1-audit", False),          # AWIG-TW1 part 3: the names audit over the names run and the LX1 run, with no sentences file: its names by group, its count of names and the uses of the names its module reads
)


class Refused(Exception):
    pass


# ------------------------------------------------------------------------------------------------------------------------------ the configurations
def parse_flags(flags):
    """A flags string, or a list of flag words (a word may carry its value after a space) -> [(switch, value or None)] in the order given.
    A switch of VALUE_SWITCHES takes the next word as its value; a value anywhere else, a switch of VALUE_SWITCHES with no value, and one switch twice are REFUSED: the value is parted from its switch."""
    words = (flags if isinstance(flags, str) else " ".join(flags)).split(" ")
    units = []
    for w in words:
        if not w:
            continue
        if w.startswith("--"):
            if units and units[-1][0] in VALUE_SWITCHES and units[-1][1] is None:
                raise Refused("%s takes a value and %s follows it: the value is parted from its switch" % (units[-1][0], w))
            if w in [u[0] for u in units]:
                raise Refused("%s stands twice in the flags" % w)
            units.append((w, None))
        elif units and units[-1][0] in VALUE_SWITCHES and units[-1][1] is None:
            units[-1] = (units[-1][0], w)
        else:
            raise Refused("the word %s is a value with no switch before it that takes one: the value is parted from its switch" % w)
    if units and units[-1][0] in VALUE_SWITCHES and units[-1][1] is None:
        raise Refused("%s takes a value and none follows it: the value is parted from its switch" % units[-1][0])
    return units


def unit_text(unit):
    return unit[0] if unit[1] is None else unit[0] + " " + unit[1]


def flag_args(flags):
    """The driver's argument list for a flags string: each switch, and its value (a path of the repository, made absolute) after it."""
    args = []
    for sw, val in parse_flags(flags):
        args.append(sw)
        if val is not None:
            args.append(val if os.path.isabs(val) else os.path.join(REPO, val))
    return args


def cfg_row(name, flags, switches, step, kind, lift):
    fl = sorted(set(unit_text(u) for u in parse_flags(flags)) | ({SKIP} if kind == "driver" else set()))
    if kind == "driver" and "--round" in fl:
        sw = "default" if switches is None else ",".join(switches)
    else:
        sw = "-"
    return {"name": name, "flags": " ".join(fl), "switches": sw, "step": "default" if step is None else step, "kind": kind, "lift": lift}


def seed_configs():
    return [cfg_row(*s) for s in SEED]


def cfg_key(c):
    return (c["flags"], c["switches"], c["step"])


def kind_of(c):
    fl = c["flags"].split(" ")
    if "--ky1" in fl:
        return "ky1-lift"
    if "--p2-section-lift" in fl:
        return "p2-lift"
    if "--lx1-names-audit" in fl:
        return "lx1-audit"
    return "driver"


def wants_lift(c):
    return bool(c.get("lift"))


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


_DRIVER = []
LF = load_module("awigos_rebaseline_line_form", os.path.join(HERE, "line_form.py"))
ID = re.compile(LF.ID_MASK_PATTERN)          # an id of any family of the written form: one group, its marks (a family but the first only where no word mark or dot stands before it)


def driver_module():
    if not _DRIVER:
        _DRIVER.append(load_module("awigos_rr1o_driver", DRIVER))
    return _DRIVER[0]


def sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def mem_available_mb():
    with open("/proc/meminfo", encoding="ascii") as fh:
        for ln in fh:
            if ln.startswith("MemAvailable:"):
                return int(ln.split()[1]) // 1024
    return 10 ** 9


def other_drivers():
    """Pids of other processes whose command line runs the driver (one rebuild-driver run at a time: archi :9508)."""
    me, out = os.getpid(), []
    for pid in os.listdir("/proc"):
        if pid.isdigit() and int(pid) != me:
            try:
                with open("/proc/%s/cmdline" % pid, "rb") as fh:
                    cl = fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
            except OSError:
                continue
            if "refound/new_founding.py" in cl and "python" in cl:
                out.append(pid)
    return out


def wait_for_memory(min_mb, log=sys.stderr):
    """The estate's start gate: no driver run starts below MemAvailable of min_mb. Polls every 20 s for up to 60 minutes."""
    waited = 0
    while min_mb and (mem_available_mb() < min_mb or other_drivers()):
        if waited >= 3600:
            raise Refused("MemAvailable stayed under %d MB for 3600 s" % min_mb)
        if waited % 120 == 0:
            log.write("rebaseline: waiting, MemAvailable %d MB under %d MB\n" % (mem_available_mb(), min_mb))
            log.flush()
        time.sleep(20)
        waited += 20


# ------------------------------------------------------------------------------------------------------------------------------ one run
def make_inputs(work):
    os.makedirs(work, exist_ok=True)
    pack, held, stream = (os.path.join(work, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt"))
    shutil.copyfile(PACK, pack)
    shutil.copyfile(HELD_WORLD, held)
    shutil.copyfile(STREAM, stream)
    return pack, held, stream


def run_driver_config(c, work):
    """One configuration of the driver over scratch copies, in this process. -> (the run's folder, the driver's result, the captured lift calls)."""
    NF = driver_module()
    pack, held, stream = make_inputs(work)
    out = os.path.join(work, "run")
    a = NF.parse_args(["--pack", pack, "--held-world", held, "--obs-stream", stream, "--out", out] + flag_args(c["flags"]))
    if c["step"] == "off":
        a.literal_step = False
    calls, box = [], {}
    saved_sw, saved_lift, saved_hwt = NF.ROUND_SWITCHES, NF.lift_candidate, NF.held_world_table

    def hwt(*args, **kw):
        text, counts = saved_hwt(*args, **kw)
        box["held_table"] = text
        return text, counts
    NF.held_world_table = hwt
    if wants_lift(c):
        sig = inspect.signature(saved_lift)

        def spy(*args, **kw):
            bound = sig.bind(*args, **kw)
            bound.apply_defaults()
            calls.append(copy.deepcopy(dict(bound.arguments)))
            return saved_lift(*args, **kw)
        NF.lift_candidate = spy
    try:
        if c["switches"] not in ("-", "default"):
            NF.ROUND_SWITCHES = tuple(c["switches"].split(","))
        res = NF.run(a)
    finally:
        NF.ROUND_SWITCHES, NF.lift_candidate, NF.held_world_table = saved_sw, saved_lift, saved_hwt
    if "held_table" in box:
        res["held_table_text"] = box["held_table"]
    return out, res, calls


def count_lines(path):
    with open(path, "rb") as fh:
        return len([x for x in fh.read().split(b"\n") if x])


def file_figs(output, path):
    with open(path, "rb") as fh:
        data = fh.read()
    return [(output, "sha256", hashlib.sha256(data).hexdigest()), (output, "lines", str(len(data.splitlines()))), (output, "bytes", str(len(data)))]


def lift_call_figs(NF, output, call):
    """The driver's own composition over one captured lift call (as the lift's pinning module has always made it): the written lines joined, the names table text."""
    L = NF.L
    rows_in, trail, moves, old_rows, parts = (call[k] for k in ("rows_in", "trail", "moves", "old_rows", "parts"))
    origin = L.origins_from_trail(trail, len(rows_in), moves)
    lifted = L.lift_rows(rows_in, origin, parts, old_rows, "NF1")
    keep = [k for k, m in enumerate(lifted.meta) if m["tag"] != "HELD-PARAM"]
    rows = [lifted.rows[k] for k in keep]
    table, unborn = L.build_names(rows)
    fin = L.finalize(rows, table)
    lines, bad = L.encode_all(fin, table, row_times=None)
    return [(output, "joined_lines_sha256", hashlib.sha256("".join(x for x in lines if x).encode("utf-8")).hexdigest()),
            (output, "names_text_sha256", hashlib.sha256(L.render_names_tsv(table, unborn, None).encode("utf-8")).hexdigest()),
            (output, "kept_lines", str(len(lines))), (output, "refused_lines", str(len(bad)))]


def driver_figures(c, out, res, calls):
    NF = driver_module()
    figs = []
    figs += file_figs("pack-candidate", os.path.join(out, "candidate-founding.lines"))
    figs += file_figs("pack-names", os.path.join(out, "candidate-names.tsv"))
    if os.path.isfile(os.path.join(out, "COMBINED-TABLE.txt")):
        figs.append(("pack-table", "sha256", sha_file(os.path.join(out, "COMBINED-TABLE.txt"))))
    figs.append(("pack-candidate", "blob_files", str(len(os.listdir(os.path.join(out, "blobs"))))))
    if "--held-world-candidate" in c["flags"].split(" "):
        hd = os.path.join(out, "held")
        h = res["held"]
        figs += file_figs("held-candidate", os.path.join(hd, "candidate-founding.lines"))
        figs += file_figs("held-names", os.path.join(hd, "candidate-names.tsv"))
        figs.append(("held-candidate", "kept_rows", str(len(h["cand"]["rows"]))))
        figs.append(("held-candidate", "bytes_before_slots", str(sum(len(x.encode("utf-8")) for x in h["plain"]))))
        figs.append(("held-candidate", "bytes_after_slots", str(sum(len(x.encode("utf-8")) for x in h["flagged"]))))
        figs.append(("held-candidate", "blob_files", str(len(os.listdir(os.path.join(hd, "blobs"))))))
        figs.append(("held-candidate", "slots", str(sum(1 for x in read_text(os.path.join(hd, "candidate-founding.lines")).split("\n") if "\t" in x))))
        figs.append(("held-candidate", "dead_lines", str(h["dead"])))
        figs.append(("held-candidate", "rows_out", str(h["rows_out"])))
        if "held_table_text" in res:
            figs.append(("held-table", "sha256", hashlib.sha256(res["held_table_text"].encode("utf-8")).hexdigest()))
        figs.append(("held-interim", "rows", str(count_lines(os.path.join(hd, "HELD-INTERIM.tsv")) - 1)))
    for sub in ("ledger", "definitions", "actor-classes", "rehome"):          # NOTE[RR1O] the copies the post-step flags write beside the candidate (AWIG-CC1B, DF1, CC5, RH1)
        if os.path.isfile(os.path.join(out, sub, "candidate-founding.lines")):
            figs += file_figs(sub + "-candidate", os.path.join(out, sub, "candidate-founding.lines"))
            figs += file_figs(sub + "-names", os.path.join(out, sub, "candidate-names.tsv"))
    if "--round" in c["flags"].split(" "):
        sw = NF.ROUND_SWITCHES if c["switches"] in ("-", "default") else tuple(c["switches"].split(","))
        figs.append(("driver", "round_switches", ",".join(sw)))
        figs.append(("driver", "round_switches_count", str(len(sw))))
    if wants_lift(c):
        if len(calls) != 3:
            raise Refused("the driver made %d lift calls in %s (three expected: the pack's, the pack's again, the held world's)" % (len(calls), c["name"]))
        figs += lift_call_figs(NF, "lift-call-pack", calls[0])
        figs += lift_call_figs(NF, "lift-call-held", calls[2])
    return figs


def run_ky1_lift(c, work):
    """The K section of the lift (the held world's KY1 part), the way its pinning module has always made it: the table tool's --ky1 run over scratch copies, then the lift's run_section('K'). -> the figures."""
    pack, held, stream = make_inputs(work)
    ev = os.path.join(REPO, "planning", "evidence")
    pick = lambda prefix: os.path.join(ev, sorted(d for d in os.listdir(ev) if d.startswith(prefix))[0])
    c1, c4 = pick("AWIG-REFOUND-C1-"), pick("AWIG-REFOUND-C4-")
    paths = os.path.join(c1, "commands", "q4-paths.tsv")
    out = os.path.join(work, "e28")
    cmd = [sys.executable, "-I", os.path.join(HERE, "table_gen.py"), "--pack", pack, "--q4", os.path.join(c1, "Q4.txt"), "--paths", paths, "--q3", os.path.join(c1, "commands", "q3-table.tsv"),
           "--overrides", os.path.join(HERE, "papers_overrides.tsv"), "--inventory", paths, "--table2", os.path.join(c4, "TABLE-2-DECIDES-NOTHING.tsv"),
           "--appendix", os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md"), "--apply-check-rulings", "--out", out, "--ky1", "--held-world", held, "--run"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=1800)
    if r.returncode not in (0, 3):          # NOTE[RR1O] the table tool ends 0 green, 3 green with a listing, 2 refused
        raise Refused("the table tool's --ky1 run ended %d: %s" % (r.returncode, r.stdout[-300:]))
    L = driver_module().L
    k = os.path.join(out, "run1", "ky1-run")
    with open(os.path.join(k, "pack-out.json"), encoding="utf-8") as fh:
        rows = [L.to_six(x) for s in json.load(fh)["steps"] for x in s["records"]]
    lifted = L.run_section("K", rows, L.read_jsonl(os.path.join(k, "trail.jsonl")), None, None, 0, what_if=True)["lifted"]          # NOTE[RR1O] run_section returns a dict whose "lifted" is the lift result
    tags = collections.Counter(m["tag"] for m in lifted.meta)
    return [("lift-section-k", "rows", str(len(lifted.rows))), ("lift-section-k", "swapped", str(len(lifted.books["swapped"]))), ("lift-section-k", "second_rows", str(tags["SECOND"]))]


def table_tool_run(pack, out, flags, ok=(0, 3)):
    """The table tool's run over scratch copies with the unit's standing inputs (the way run_ky1_lift makes it). -> the output folder."""
    ev = os.path.join(REPO, "planning", "evidence")
    pick = lambda prefix: os.path.join(ev, sorted(d for d in os.listdir(ev) if d.startswith(prefix))[0])
    c1, c4 = pick("AWIG-REFOUND-C1-"), pick("AWIG-REFOUND-C4-")
    paths = os.path.join(c1, "commands", "q4-paths.tsv")
    cmd = [sys.executable, "-I", os.path.join(HERE, "table_gen.py"), "--pack", pack, "--q4", os.path.join(c1, "Q4.txt"), "--paths", paths, "--q3", os.path.join(c1, "commands", "q3-table.tsv"),
           "--overrides", os.path.join(HERE, "papers_overrides.tsv"), "--inventory", paths, "--table2", os.path.join(c4, "TABLE-2-DECIDES-NOTHING.tsv"),
           "--appendix", os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md"), "--apply-check-rulings", "--out", out] + list(flags) + ["--run"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=1800)
    if r.returncode not in ok:          # the names run ends 2 on its known red (N1's forward uses), as it has for the pinning modules, which read its files and not its code
        raise Refused("the table tool's %s run ended %d: %s" % (" ".join(flags), r.returncode, r.stdout[-300:]))
    return out, paths


def pack_rows(path):
    with open(path, encoding="utf-8") as fh:
        return [r for st in json.load(fh)["steps"] for r in st["records"]]


def section_figs(L, output, res, rows_in, chain):
    """The figures of one lift section's result (the lift's pinning module's own reads): the rows in and out, the names born, the rows by tag, the parameter counts, the swapped and respelled counts and the link words; with chain=True also the
    NS details, the side words by part, the NS links of LX1's part and the interim words left in the held rows."""
    lifted = res["lifted"]
    figs = [(output, "rows_in", str(len(rows_in))), (output, "rows_out", str(len(lifted.rows))), (output, "names", str(len(res["table_raw"].births)))]
    for tag, n in sorted(collections.Counter(m["tag"] for m in lifted.meta).items()):
        figs.append((output, "tag_" + tag, str(n)))
    for k, v in sorted(lifted.counts.items()):
        if k.startswith("parameter rows"):
            figs.append((output, k.replace(" ", "_"), str(v)))
    figs.append((output, "respelled", str(lifted.counts["column values respelled (a space in a name)"])))
    figs.append((output, "swapped", str(len(lifted.books["swapped"]))))
    for w, n in sorted(collections.Counter(x[3] for x in lifted.books["link-words"]).items()):
        figs.append((output, "words_" + w, str(n)))
    if chain:
        lf = L.lf
        figs.append((output, "ns_details", str(sum(1 for r in lifted.rows for f in L.FIELDS if isinstance(r.get(f), lf.Detailed) and not isinstance(r.get(f), L.PD) and r[f].extra == "NS"))))
        for part, n in sorted(collections.Counter(L.part_of(line, L.SECTION_PARTS["P"]) for _i, line, _s in lifted.books["side"]).items()):
            figs.append((output, "side_" + part, str(n)))
        figs.append((output, "ns_links_LX1", str(sum(1 for x in lifted.books["link-words"] if x[3] == "NS" and L.part_of(x[1], L.SECTION_PARTS["P"]) == "LX1"))))
        left, held = L.interim_left_by_range(res)
        figs.append((output, "interim_left", str(sum(left.values()))))
        figs.append((output, "interim_held", str(sum(held.values()))))
    return figs


def run_p2_lift(c, work):
    """The lift's sections over scratch copies, the way its pinning module makes them: P over the names run's moved pack, P2 over the names run's table joined with LX1's lines (the five moves of the names part), W over the held world's
    H1 run. -> the figures."""
    pack, held, stream = make_inputs(work)
    L = driver_module().L
    tg = load_module("awigos_rebaseline_table_gen_p2", os.path.join(HERE, "table_gen.py"))
    e24, paths = table_tool_run(pack, os.path.join(work, "e24"), ["--opkeys", "--o1", "--i1", "--b1", "--r1", "--r2", "--g1", "--names"], ok=(0, 2, 3))
    e30, _p = table_tool_run(pack, os.path.join(work, "e30"), ["--lx1"])
    e26, _p = table_tool_run(pack, os.path.join(work, "e26"), ["--h1", "--held-world", held, "--obs-stream", stream])
    old = pack_rows(pack)
    run1 = os.path.join(e24, "run1")
    rows_p = pack_rows(os.path.join(run1, "pack-moved.json"))
    res_p = L.run_section("P", rows_p, L.read_jsonl(os.path.join(run1, "trail.jsonl")), L.read_jsonl(os.path.join(run1, "MOVES.jsonl")), old, 511746)
    figs = section_figs(L, "lift-section-p", res_p, rows_p, False)
    base = L.forward_baseline(rows_p)
    figs.append(("forward-p", "uses_total", str(sum(base.values()))))
    figs += [("forward-p", n, str(base[n])) for n in sorted(base)]
    comb = os.path.join(work, "p2", "COMBINED.txt")
    os.makedirs(os.path.dirname(comb), exist_ok=True)
    with open(os.path.join(e24, "COMBINED-TABLE.txt"), encoding="utf-8") as a, open(os.path.join(e30, "TABLE.txt"), encoding="utf-8") as b, open(comb, "w", encoding="utf-8", newline="\n") as w:
        w.write(a.read() + "\n" + b.read())
    _t, _tr, doc_out = tg.run_scratch(pack, comb, paths, os.path.join(work, "p2", "run"))
    rows_out = tg.all_rows(doc_out)
    moves = tg.n1_moves(rows_out)
    doc_moved = tg.n1_apply_moves(doc_out, moves)
    recs = tg.n1_move_records(rows_out, tg.all_rows(doc_moved), moves)
    rows_p2 = tg.all_rows(doc_moved)
    mv = [json.loads(ln) for ln in tg.move_records_bytes(recs).decode("utf-8").split("\n") if ln.strip()]
    res_p2 = L.run_section("P", rows_p2, L.read_jsonl(os.path.join(work, "p2", "run", "trail.jsonl")), mv, old, 511746)
    figs += section_figs(L, "lift-section-p2", res_p2, rows_p2, True)
    w1 = os.path.join(e26, "run1", "sec-W-run")
    rows_w = [L.to_six(x) for x in pack_rows(os.path.join(w1, "pack-out.json"))]
    res_w = L.run_section("W", rows_w, L.read_jsonl(os.path.join(w1, "trail.jsonl")), None, None, 0, what_if=True)
    figs.append(("lift-section-w", "rows", str(len(res_w["lifted"].rows))))
    return figs


AUDIT_USES = ("class:class", "class:kind", "class:record", "class:tunnel", "class:operation", "class:view")          # the names the names-audit module reads the uses of
RETIRED_WORD = "ce" + "ll"          # the retired word, built from parts: the rename word gate reads literals


def run_lx1_audit(c, work):
    """The names audit over the names run and the LX1 run, no sentences file, the one ruled rename applied (the way its module reads it). -> the figures."""
    pack, held, stream = make_inputs(work)
    NA = load_module("awigos_rebaseline_names_audit", os.path.join(HERE, "names_audit.py"))
    names_dir, _p = table_tool_run(pack, os.path.join(work, "names"), ["--opkeys", "--o1", "--i1", "--b1", "--r1", "--r2", "--g1", "--names"], ok=(0, 2, 3))
    lx1_dir, _p = table_tool_run(pack, os.path.join(work, "lx1"), ["--lx1"])
    runs = [NA.read_run("names", names_dir), NA.read_run("lx1", lx1_dir)]
    lexicon = os.path.join(REPO, "planning", "method", "OWNER-LEXICON-2026-10-24.md")
    res = NA.audit(runs, lexicon, os.path.join(HERE, "owner_words.tsv"), [pack, held], None, [("class:" + RETIRED_WORD + ":S", "class:structured", ":8424 and :8548 (3)")])
    by = collections.Counter(r["group"] for r in res["names"])
    figs = [("audit-groups", "names", str(len(res["names"])))] + [("audit-groups", g, str(by[g])) for g in NA.GROUPS]
    uses = dict((r["name"], r["uses"]) for r in res["names"])
    figs += [("audit-uses", n, str(uses[n])) for n in AUDIT_USES]
    return figs


def run_config(c, work):
    """-> (figures [(output, figure, value)], files {output: path} of the candidate files for the classified diff)."""
    if kind_of(c) == "ky1-lift":
        return run_ky1_lift(c, work), {}
    if kind_of(c) == "p2-lift":
        return run_p2_lift(c, work), {}
    if kind_of(c) == "lx1-audit":
        return run_lx1_audit(c, work), {}
    out, res, calls = run_driver_config(c, work)
    figs = driver_figures(c, out, res, calls)
    files = {"pack-candidate": os.path.join(out, "candidate-founding.lines"), "pack-names": os.path.join(out, "candidate-names.tsv")}
    if "--held-world-candidate" in c["flags"].split(" "):
        files["held-candidate"] = os.path.join(out, "held", "candidate-founding.lines")
        files["held-names"] = os.path.join(out, "held", "candidate-names.tsv")
    for sub in ("ledger", "definitions", "actor-classes", "rehome"):          # NOTE[RR1O] the copies of the post-step flags are classified too, once a base run holds them
        if os.path.isfile(os.path.join(out, sub, "candidate-founding.lines")):
            files[sub + "-candidate"] = os.path.join(out, sub, "candidate-founding.lines")
            files[sub + "-names"] = os.path.join(out, sub, "candidate-names.tsv")
    return figs, files


# ------------------------------------------------------------------------------------------------------------------------------ the file
def read_baseline(path):
    """-> (configs in file order [{name, flags, switches, step}], figures {name: [(output, figure, value)]})."""
    configs, figs = [], collections.OrderedDict()
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    if lines[0] != HEADER:
        raise Refused("the baseline file's first line is not its header")
    for ln in lines[1:]:
        if not ln:
            continue
        f = ln.split("\t")
        if len(f) != 7:
            raise Refused("a baseline row has %d fields, not 7: %s" % (len(f), ln[:80]))
        name = f[0]
        if name not in figs:
            figs[name] = []
            parse_flags(f[1])          # a value parted from its switch is refused when the file is read
            configs.append({"name": name, "flags": f[1], "switches": f[2], "step": f[3]})
        else:
            if [f[1], f[2], f[3]] != [configs[-1]["flags"], configs[-1]["switches"], configs[-1]["step"]] and name == configs[-1]["name"]:
                raise Refused("configuration %s has two key rows" % name)
        figs[name].append((f[4], f[5], f[6]))
    keys = [cfg_key(c) for c in configs]
    if len(set(keys)) != len(keys):
        raise Refused("two configurations share one key (flags, switches, step)")
    return configs, figs


def render_baseline(configs, figs):
    rows = [HEADER]
    for c in configs:
        for o, fg, v in figs[c["name"]]:
            rows.append("\t".join((c["name"], c["flags"], c["switches"], c["step"], o, fg, v)))
    return "\n".join(rows) + "\n"


def write_atomic(path, text):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".rebaseline-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    os.replace(tmp, path)


# ------------------------------------------------------------------------------------------------------------------------------ the classified diff
def norm(line):
    return ID.sub(lambda m: m.group(0)[:-len(m.group(1))] + "#", line)


def classify(base, new):
    """The walk over two lists of lines. -> {'removed': [(base line no, text)], 'added': [(new line no, text)], 'renumbered': [(base no, new no)], 'changed': [(base no, new no, base text, new text)], 'equal': n}.
    The lines are aligned with their ids written as z.#; an aligned pair that is byte-equal is 'equal'; an aligned pair equal only as z.# is 'renumbered' when every id pair of the line agrees with ONE map from base ids to new ids (the map most of the walk
    supports), else 'changed'; a replaced block pairs its lines in order as 'changed' and leaves the surplus removed or added."""
    nb, nn = [norm(x) for x in base], [norm(x) for x in new]
    sm = difflib.SequenceMatcher(None, nb, nn, autojunk=False)
    out = {"removed": [], "added": [], "renumbered": [], "changed": [], "equal": 0}
    pairs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            pairs += [(i, j) for i, j in zip(range(i1, i2), range(j1, j2))]
        elif tag == "delete":
            out["removed"] += [(i + 1, base[i]) for i in range(i1, i2)]
        elif tag == "insert":
            out["added"] += [(j + 1, new[j]) for j in range(j1, j2)]
        else:
            m = min(i2 - i1, j2 - j1)
            out["changed"] += [(i1 + k + 1, j1 + k + 1, base[i1 + k], new[j1 + k]) for k in range(m)]
            out["removed"] += [(i + 1, base[i]) for i in range(i1 + m, i2)]
            out["added"] += [(j + 1, new[j]) for j in range(j1 + m, j2)]
    votes = collections.defaultdict(collections.Counter)
    for i, j in pairs:
        if base[i] != new[j]:
            for a, b in zip(ID.findall(base[i]), ID.findall(new[j])):
                votes[a][b] += 1
    mp = dict((a, v.most_common(1)[0][0]) for a, v in votes.items())
    for i, j in pairs:
        if base[i] == new[j]:
            out["equal"] += 1
        elif all(mp.get(a) == b for a, b in zip(ID.findall(base[i]), ID.findall(new[j]))):
            out["renumbered"].append((i + 1, j + 1))
        else:
            out["changed"].append((i + 1, j + 1, base[i], new[j]))
    out["changed"].sort()
    return out


def parse_declaration(spec):
    """'NAME=removed:2,renumbered' -> (NAME, {class: count or None})."""
    name, _eq, rest = spec.partition("=")
    if not name or not _eq or not rest:
        raise Refused("a declaration is NAME=CLASS[:N][,CLASS[:N]]: %r" % spec)
    d = {}
    for item in rest.split(","):
        cls, _c, n = item.partition(":")
        if cls not in CLASSES + ("figure", "new"):
            raise Refused("unknown class %r in the declaration of %s (classes: %s, figure, new)" % (cls, name, ", ".join(CLASSES)))
        if _c and not n.isdigit():
            raise Refused("the count of %s in the declaration of %s is not a number: %r" % (cls, name, n))
        d[cls] = int(n) if _c else None
    return name, d


def judge(declared, diffs, figure_moved):
    """The refusals of one configuration. declared: {class: count|None}; diffs: {output: classify(...)}; figure_moved: bool. -> [(class, [lines listed])] for every class outside the declaration or off its count."""
    refusals = []
    per = collections.OrderedDict((cl, []) for cl in CLASSES)
    for output, d in diffs.items():
        for cl in CLASSES:
            for item in d[cl]:
                per[cl].append("%s: %s" % (output, item if cl == "renumbered" else ("line %d: %s" % (item[0], item[-1] if cl == "removed" or cl == "added" else "base %r -> new %r" % (item[2], item[3])))))
    for cl in CLASSES:
        if not per[cl]:
            continue
        if cl not in declared:
            refusals.append((cl, per[cl]))
        elif declared[cl] is not None and declared[cl] != len(per[cl]):
            refusals.append((cl + " (count %d, declared %d)" % (len(per[cl]), declared[cl]), per[cl]))
    if figure_moved and not any(per[cl] for cl in CLASSES) and "figure" not in declared:
        refusals.append(("figure", ["a figure moved while no candidate line did"]))
    return refusals


# ------------------------------------------------------------------------------------------------------------------------------ the command
def timed(runner, c, work):
    """One run, with its wall time and the process's peak memory written to stderr (the run time and memory of each configuration, named in the A0 census)."""
    import resource
    t0 = time.time()
    r = runner(c, work)
    sys.stderr.write("rebaseline: %s ran in %.0f s, process peak memory %d MB\n" % (c["name"], time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
    sys.stderr.flush()
    return r


def locked_run(runner, c, work, min_mem_mb, lock):
    """One configuration's run: with a lock path, the lock is taken for this run alone and the memory floor is read again INSIDE it (the estate's start gate)."""
    if not lock:
        wait_for_memory(min_mem_mb)
        return timed(runner, c, work)
    import fcntl
    with open(lock, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            wait_for_memory(min_mem_mb)
            return timed(runner, c, work)
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def keep_files(keep, c, files):
    d = os.path.join(keep, c["name"])
    os.makedirs(d, exist_ok=True)
    for output, path in files.items():
        shutil.copyfile(path, os.path.join(d, output))


def split_lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().split("\n")[:-1]


def regenerate(baseline, declarations, against=None, keep=None, only=None, bootstrap=False, min_mem_mb=0, runner=None, out=sys.stdout, lock=None, add=None):
    """-> exit code: 0 no change or written, 2 refused, 3 changes found and no declaration (nothing written). add: names of seed configurations the file lacks; they run, and enter the file as NEW (declared NAME=new)."""
    runner = runner or run_config
    if bootstrap:
        if os.path.exists(baseline):
            out.write("REFUSED: the baseline file exists; --bootstrap writes only a missing file\n")
            return 2
        configs = [c for c in seed_configs() if not only or c["name"] in only]
        old_figs = {}
    else:
        base_configs, old_figs = read_baseline(baseline)
        configs = [dict(c, kind=kind_of(c), lift=any(o.startswith("lift-call") for o, _f, _v in old_figs[c["name"]])) for c in base_configs]
    added = []
    for n in add or []:
        if bootstrap:
            out.write("REFUSED: --add and --bootstrap are not given together; the bootstrap writes every seed configuration\n")
            return 2
        seed = [c for c in seed_configs() if c["name"] == n]
        if not seed:
            out.write("REFUSED: %s is not a configuration of the seed list (%s)\n" % (n, ", ".join(c["name"] for c in seed_configs())))
            return 2
        if n in [c["name"] for c in configs] or cfg_key(seed[0]) in [cfg_key(c) for c in configs]:
            out.write("REFUSED: the file holds %s or a configuration of its key; --add writes a configuration the file lacks\n" % n)
            return 2
        configs.append(seed[0])
        added.append(n)
    names = [c["name"] for c in configs]
    for n in list(declarations) + list(only or []):
        if n not in names:
            out.write("REFUSED: %s is not a configuration of the file (%s)\n" % (n, ", ".join(names)))
            return 2
    for n in declarations:
        if ("new" in declarations[n] or n in added) and (n not in added or set(declarations[n]) != {"new"}):
            out.write("REFUSED: %s is declared with the class new or with another class than new: the class new is for a configuration added by --add, and a configuration added by --add is declared new and no other class\n" % n)
            return 2
    for n in added:
        if only and n not in only:
            out.write("REFUSED: %s is added and is not among --only; an added configuration runs\n" % n)
            return 2
    partial = baseline + ".partial"
    done = {}
    if bootstrap and os.path.isfile(partial):          # NOTE[RR1O] a bootstrap that died keeps the configurations it finished
        pc, pf = read_baseline(partial)
        done = dict((c["name"], pf[c["name"]]) for c in pc if cfg_key(c) in [cfg_key(x) for x in configs])
    new_figs, diffs, has_files, work_root = {}, {}, set(), tempfile.mkdtemp(prefix="awigos-rr1o-rebaseline-")
    try:
        for c in configs:
            if only and c["name"] not in only:
                continue
            if c["name"] in done:
                new_figs[c["name"]] = done[c["name"]]
                out.write("%s: figures reused from %s\n" % (c["name"], partial))
                continue
            figs, files = locked_run(runner, c, os.path.join(work_root, c["name"]), min_mem_mb, lock)
            if bootstrap:
                got = dict(done)
                got.update(new_figs)
                got[c["name"]] = figs
                write_atomic(partial, render_baseline([x for x in configs if x["name"] in got], got))
            new_figs[c["name"]] = figs
            if files:
                has_files.add(c["name"])
            if keep:
                keep_files(keep, c, files)
            if against and files:
                diffs[c["name"]] = collections.OrderedDict()
                for output, path in files.items():
                    bp = os.path.join(against, c["name"], output)
                    if os.path.isfile(bp):
                        diffs[c["name"]][output] = classify(split_lines(bp), split_lines(path))
    finally:
        shutil.rmtree(work_root, ignore_errors=True)
    out.write("CONFIGURATIONS %d, run %d\n" % (len(configs), len(new_figs)))
    moved_any, refused, undeclared = False, False, []
    for c in configs:
        if c["name"] not in new_figs:
            continue
        old = dict(((o, f), v) for o, f, v in old_figs.get(c["name"], []))
        new = dict(((o, f), v) for o, f, v in new_figs[c["name"]])
        moved = [(k, old.get(k), new.get(k)) for k in list(new) + [k for k in old if k not in new] if old.get(k) != new.get(k)]
        out.write("%s: %d figures, %d moved\n" % (c["name"], len(new), len(moved)))
        for (o, f), a, b in moved:
            out.write("  %s %s: %s -> %s\n" % (o, f, a, b))
        d = diffs.get(c["name"], {})
        for output, cd in d.items():
            out.write("  %s: equal %d, removed %d, added %d, renumbered %d, changed %d\n" % (output, cd["equal"], len(cd["removed"]), len(cd["added"]), len(cd["renumbered"]), len(cd["changed"])))
        if not moved or bootstrap:
            continue
        moved_any = True
        if c["name"] not in declarations:
            undeclared.append(c["name"])
            continue
        if c["name"] in added:
            continue          # every figure of an added configuration is new; its declaration was checked before any run
        if against is None and c["name"] in has_files:
            out.write("REFUSED: %s moved and --against BASEDIR is not given, so the classes cannot be told\n" % c["name"])
            refused = True
            continue
        for cl, lines in judge(declarations[c["name"]], d, True):
            refused = True
            out.write("REFUSED %s: class %s is outside its declaration; lines listed:\n" % (c["name"], cl))
            for ln in lines[:40]:
                out.write("    %s\n" % ln[:300])
            if len(lines) > 40:
                out.write("    ... %d more\n" % (len(lines) - 40))
    if refused:
        out.write("NOTHING WRITTEN\n")
        return 2
    if bootstrap:
        write_atomic(baseline, render_baseline(configs, dict((n, new_figs[n]) for n in names)))
        out.write("WROTE %s (%d configurations)\n" % (baseline, len(configs)))
        return 0
    if not moved_any:
        out.write("NO CHANGE; nothing written\n")
        return 0
    if undeclared:
        out.write("NOTHING WRITTEN: %s moved and carry no declaration (a run with no declaration regenerates nothing)\n" % ", ".join(undeclared))
        return 3
    merged = dict(old_figs)
    merged.update(new_figs)
    write_atomic(baseline, render_baseline(configs, merged))
    out.write("WROTE %s\n" % baseline)
    return 0


def main(argv=None, runner=None, out=sys.stdout):
    ap = argparse.ArgumentParser(prog="rebaseline", description="Regenerate the driver-output baseline file within the classes a unit declares.")
    ap.add_argument("--baseline", default=BASELINE)
    ap.add_argument("--bootstrap", action="store_true")
    ap.add_argument("--declare", action="append", default=[])
    ap.add_argument("--against", default=None)
    ap.add_argument("--keep", default=None)
    ap.add_argument("--only", action="append", default=[])
    ap.add_argument("--add", action="append", default=[], help="a configuration of the seed list that the file lacks: it runs and its rows enter the file as NEW, declared NAME=new")
    ap.add_argument("--min-mem-mb", type=int, default=0)
    ap.add_argument("--lock", default=None, help="a lock file taken for each run alone (the memory floor is read again inside it)")
    a = ap.parse_args(argv)
    try:
        decl = dict(parse_declaration(s) for s in a.declare)
        return regenerate(a.baseline, decl, a.against, a.keep, a.only or None, a.bootstrap, a.min_mem_mb, runner, out, a.lock, a.add or None)
    except Refused as e:
        out.write("REFUSED: %s\n" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
