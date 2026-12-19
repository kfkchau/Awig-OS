# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register.
# C9 P9c — THE NEEDS INSTRUMENT (planning/exec/C9-P9c-THE-NEEDS-MEASURED-ON-THE-LAB-BODY.md; archi :6282). Grown
# from the journey driver (tools/bench/journey.py): it runs tests/test_c9_p9c_the_needs_measured.py's
# measure_unit() on the LINUX carrier directly, or boots Awig OS's own core into the standing lab guest, ONE NESTED
# QEMU AT A TIME under the guest lock, and writes a needs FILE: per cell the unit processing time and the unit
# storage bytes, the spread, the verdict by one stated bound, and the mix beside them. It reuses bench_body.py's
# guest plumbing (seed from a tree, build, mkdisk) and the test module's own locked boot; no body code is edited
# for timing. It writes only under the output folder it is given. POWER IS NEVER MEASURED HERE (the VM honesty
# law, design/63 :233-234). Rows reach a record only by an owner act through the gate, never from this tool.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9 P9c — the needs instrument.

Usage (run from the repo root):
    python3 tools/bench/needs.py <function> <cell> <performer> [n] [--rate OPS_PER_S] [--tag T] [--tree PATH] [--plant]
        function   a fixture function of tests/test_c9_p9c_the_needs_measured.FUNCTIONS (core, recording)
        cell       <answer tier>/<trace tier>, e.g. live-open/full-row or sealed-set/full-row
        performer  linux (the carrier, in-process) or body (the lab guest, one nested qemu per run)
        n          runs, at least 5 (default 5)
        --rate     the owner's rate in decided operations per second; the fixtures' default is plainly synthetic
        --tree     the tree the guest is seeded from (a git clone of HEAD); default the working tree
        --plant    A2 (a): n planted pairs (a clean run and a spun run in one process), n >= 1, written under planted/

Every write lands under planning/evidence/C9-P9c-THE-NEEDS-MEASURED-ON-THE-LAB-BODY/<performer>/<tag>/.

A reading is `measured: true` only if the n >= 5 runs' max over min is at most MAX_OVER_MIN (1.7: the lab's
recorded +-25 % spread, 1.25 / 0.75 = 1.67, rounded up). A cell with no performer is written `measured: false`,
mix `no performer`, never a number.
"""

import hashlib
import json
import math
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (os.path.join(ROOT, "src"), os.path.join(ROOT, "tests"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

EVID = os.path.join(ROOT, "planning", "evidence", "C9-P9c-THE-NEEDS-MEASURED-ON-THE-LAB-BODY")

MIN_RUNS = 5
MAX_OVER_MIN = 1.7
RESOURCES = ("power", "processing", "storage")
UNITS = {"power": "milliwatt", "processing": "permille", "storage": "byte-per-second"}
POWER_MIX = "lab body: no power meter (VM honesty, design/63 :233-234)"
NO_PERFORMER_MIX = "no performer"
#: a plainly synthetic rate: never the owner's number (the fixture's stand-in; the owner's replaces it)
DEFAULT_RATE = 100.0
RATE_NOTE = "synthetic fixture rate, decided operations per second; the owner's number replaces it"


def _sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")
    return path


def _tm():
    import test_c9_p9c_the_needs_measured as tm
    return tm


# ---------------------------------------------------------------------------------------------------
# THE VERDICT — one stated bound, applied to a run set.
# ---------------------------------------------------------------------------------------------------
def verdict(values, bound=MAX_OVER_MIN, min_runs=MIN_RUNS):
    """{n, median, min, max, ratio, measured, word} over the per-run readings. `measured` only if there are at
    least `min_runs` runs, every reading is positive and max over min is at most `bound`; wider is the word
    `unstable`, too few is `too few runs`."""
    vals = [float(v) for v in values]
    n = len(vals)
    out = {"n": n, "median": None, "min": None, "max": None, "ratio": None, "measured": False}
    if n == 0:
        out["word"] = "too few runs"
        return out
    out.update(median=statistics.median(vals), min=min(vals), max=max(vals))
    if n < min_runs:
        out["word"] = "too few runs (n=%d < %d)" % (n, min_runs)
        return out
    if out["min"] <= 0:
        out["word"] = "unstable (a reading at or below zero)"
        return out
    out["ratio"] = out["max"] / out["min"]
    if out["ratio"] <= bound:
        out["measured"], out["word"] = True, "stable"
    else:
        out["word"] = "unstable"
    return out


# ---------------------------------------------------------------------------------------------------
# THE NEEDS — a unit cost times the owner's rate, per resource, each with its own measured flag (H1).
# ---------------------------------------------------------------------------------------------------
def _leaf(value, measured, mix):
    return {"value": value, "measured": measured, "mix": mix}


def power_leaf():
    return _leaf(None, False, POWER_MIX)


def cell_reading(function, cell, runs, rate, config=None):
    """One cell's reading from its runs (each a measure_unit figure, with `run_sha256` set by the runner)."""
    tm = _tm()
    config = dict(config or {})
    unit = verdict([r["unit_us"] for r in runs])
    stor = verdict([r["bytes_per_op"] for r in runs])
    first = runs[0]
    mix = {"function": function, "cell": cell, "operations": ["%s x%d" % (op, w) for op, w in first["mix_weights"].items()],
           "ops_per_run": first["ops_decided"], "n": len(runs),
           "world_rows_at_start": sorted({r["world_rows_at_start"] for r in runs}),
           "carrier": first["carrier"], "performer": first["performer_detail"],
           "rate_ops_per_s": rate, "rate_note": RATE_NOTE,
           "run_sha256": [r.get("run_sha256") for r in runs]}
    mix.update(config)

    def stated(v, what):
        return dict(mix, resource=what, spread_max_over_min=("%.3f" % v["ratio"]) if v["ratio"] is not None else None,
                    bound=MAX_OVER_MIN, verdict=v["word"])
    proc_value = int(math.ceil(unit["median"] * rate / 1000.0)) if unit["measured"] else None
    stor_value = int(math.ceil(stor["median"] * rate)) if stor["measured"] else None
    needs = {"power": power_leaf(),
             "processing": _leaf(proc_value, unit["measured"], stated(unit, "processing")),
             "storage": _leaf(stor_value, stor["measured"], stated(stor, "storage"))}
    return {"function": function, "cell": cell, "performer_exists": True,
            "unit_us": unit, "bytes_per_op": stor, "needs": needs, "units": dict(UNITS), "rate": rate,
            "runs": [{k: r[k] for k in ("unit_us", "bytes_per_op", "total_bytes", "world_rows_at_start", "spin_us")}
                     | {"run_sha256": r.get("run_sha256")} for r in runs]}


def no_performer_reading(function, cell, rate):
    """A cell that no built performer decides: never a number, `measured: false`, mix `no performer`."""
    needs = {"power": power_leaf(),
             "processing": _leaf(None, False, NO_PERFORMER_MIX),
             "storage": _leaf(None, False, NO_PERFORMER_MIX)}
    return {"function": function, "cell": cell, "performer_exists": False, "unit_us": None, "bytes_per_op": None,
            "needs": needs, "units": dict(UNITS), "rate": rate, "runs": []}


def build_file(function, performer, readings, rate, extra=None):
    """The needs file: keyed by cell, each cell carrying the `needs` leaves a `survival-needs` row holds
    ({resource: {value, measured, mix}, units}) beside the detailed reading. Owners map cell -> form."""
    cells = {}
    for r in readings:
        cell_row = {res: r["needs"][res] for res in RESOURCES}
        cell_row["units"] = dict(r["units"])
        cells[r["cell"]] = {"needs": cell_row, "reading": {k: v for k, v in r.items() if k not in ("needs", "units")}}
    out = {"figure": "survival-needs-file", "function": function, "performer": performer,
           "rate": {"ops_per_s": rate, "note": RATE_NOTE}, "min_runs": MIN_RUNS, "bound_max_over_min": MAX_OVER_MIN,
           "resources": list(RESOURCES), "units": dict(UNITS), "cells": cells}
    out.update(extra or {})
    return out


def check_power_never_measured(file):
    """A4: every power need in the file is null, `measured: false`, with the VM-honesty mix. Returns the list
    of problems (empty = clean)."""
    problems = []
    for cell, body in sorted((file.get("cells") or {}).items()):
        leaf = (body.get("needs") or {}).get("power")
        if leaf != {"value": None, "measured": False, "mix": POWER_MIX}:
            problems.append("cell %r: power is %r, not null / measured false / the VM-honesty mix" % (cell, leaf))
    return problems


def check_instrument_moves(instrument, light, heavy):
    """The plant's own check: an instrument reading of a planted HEAVIER form must exceed the reading of the
    lighter one. `instrument(cell) -> unit_us`. A constant instrument returns equal readings and reds."""
    return instrument(heavy) > instrument(light)


# ---------------------------------------------------------------------------------------------------
# THE RUNNERS
# ---------------------------------------------------------------------------------------------------
def _run_dir(performer, tag, function, cell, evid=None):
    d = os.path.join(evid or EVID, performer, tag, function, _tm().cell_safe(cell))
    os.makedirs(d, exist_ok=True)
    return d


def run_linux(function, cell, n, out_dir, k=None, spin_us=0):
    """n runs on the Linux carrier, in-process (journey.py's own pattern). Writes run-<i>.json under out_dir."""
    tm = _tm()
    runs = []
    for i in range(n):
        fig = tm.measure_unit(function, cell, k or tm.K_OPS, spin_us=spin_us)
        path = _write_json(os.path.join(out_dir, "run-%d.json" % i), fig)
        fig["run_sha256"] = _sha256(path)
        print("linux run %d: %s %s unit=%.1f us bytes/op=%.2f" % (i, function, cell, fig["unit_us"], fig["bytes_per_op"]))
        runs.append(fig)
    return runs


GUEST_KERNEL = "6.8.0-134-generic"
WD_NEEDS = "<HOME>/p9cbench"      # this unit's OWN guest scratch


def _preflight(bb):
    r = bb.guest("uname -r; free -m | awk '/Mem:/{print $7}'", timeout=40, check=True)
    lines = r.stdout.decode().split()
    assert lines[0] == GUEST_KERNEL, "guest kernel is %r, expected %r (EP-00 rule 9)" % (lines[0], GUEST_KERNEL)
    avail = int(lines[1]) if len(lines) > 1 and lines[1].isdigit() else 0
    assert avail >= 1000, "guest available memory %d MiB < 1000 MiB floor — wait, never stack boots" % avail
    return lines[0], avail


def _seed_from(bb, tree, wd):
    import subprocess
    tar = subprocess.run(["tar", "-czf", "-", "-C", tree, "src", "tests"], capture_output=True, timeout=180, check=True)
    bb.guest("rm -rf %s && mkdir -p %s" % (wd, wd), timeout=30, check=True)
    bb.guest("tar -xzf - -C %s" % wd, timeout=180, check=True, inp=tar.stdout)


def run_body(function, cell, n, out_dir, tree=None, planted=False, wait_s=300):
    """n runs on the lab body: seed from `tree`, one LEDGER build, then n times (mkdisk, one locked nested boot,
    read the P9CFIG line). One nested qemu at a time; the guest's free memory is checked before each."""
    import bench_body as bb
    tm = _tm()
    wd = WD_NEEDS
    kernel, avail = _preflight(bb)
    _seed_from(bb, tree or ROOT, wd)
    out, buildtxt = bb.build_ledger(wd=wd)
    runs, t_runs = [], []
    runmod = tm.body_runmod(function, cell, planted)
    for i in range(n):
        _preflight(bb)
        img = bb.mkdisk("needs-%s-%d" % (tm.cell_safe(cell), i), tree=True, runmod=runmod, wd=wd)
        t0 = time.time()
        serial = tm._boot(out, img, "needs-%s-%d" % (tm.cell_safe(cell), i), wd=wd, wait_s=wait_s)
        wall = time.time() - t0
        fig = tm.parse_fig(serial)
        assert fig is not None and "BODY-HALT" in serial, "run %d: no %s line / no BODY-HALT:\n%s" % (
            i, tm.FIG_MARKER, serial[-2000:])
        fig["wall_launch_to_halt_s"] = round(wall, 1)
        fig["guest"] = {"kernel": kernel, "qemu": tm._QEMU, "build": "LEDGER=1 body/build.sh",
                        "tree": tree or ROOT}
        path = _write_json(os.path.join(out_dir, "run-%d.json" % i), fig)
        sha = _sha256(path)
        if planted:
            fig["clean"]["run_sha256"] = sha
            print("body run %d (planted pair): clean=%.1f planted=%.1f spin=%d raise=%.1f us (wall %.1f s)" % (
                i, fig["clean"]["unit_us"], fig["planted"]["unit_us"], fig["spin_us"], fig["raise_us"], wall))
        else:
            fig["run_sha256"] = sha
            print("body run %d: %s %s unit=%.1f us bytes/op=%.2f (wall %.1f s)" % (
                i, function, cell, fig["unit_us"], fig["bytes_per_op"], wall))
        runs.append(fig)
        t_runs.append(wall)
    return runs


def measure_cell(function, cell, performer, n=MIN_RUNS, rate=DEFAULT_RATE, tag="run", tree=None, evid=None):
    """The whole instrument for one (function, cell, performer): the runs, the reading, the files."""
    tm = _tm()
    out_dir = _run_dir(performer, tag, function, cell, evid)
    if cell not in tm.PERFORMERS:
        reading = no_performer_reading(function, cell, rate)
    else:
        assert n >= MIN_RUNS, "n must be at least %d (H4)" % MIN_RUNS
        runs = run_linux(function, cell, n, out_dir) if performer == "linux" else run_body(
            function, cell, n, out_dir, tree=tree)
        config = {}
        if performer == "body":
            config = {"guest": "pinned lab guest %s, nested qemu: %s" % (GUEST_KERNEL, tm._QEMU),
                      "build": "LEDGER=1 body/build.sh, embedded CPython from the sealed image"}
        reading = cell_reading(function, cell, runs, rate, config)
    f = build_file(function, performer, [reading], rate)
    path = _write_json(os.path.join(out_dir, "needs-%s-%s.json" % (function, tm.cell_safe(cell))), f)
    print("wrote", path)
    return f


def measure_planted(function, cell, performer, n=3, tag="plant", tree=None, evid=None):
    """THE PLANT, A2 (a): n runs of the planted pair (a clean run and a run with a spin of a stated number of
    microseconds in this one cell's path, same process). The reading of the cell must RISE by at least
    PLANT_RAISE_FLOOR of the spin in every run."""
    tm = _tm()
    out_dir = os.path.join(_run_dir(performer, tag, function, cell, evid), "planted")
    os.makedirs(out_dir, exist_ok=True)
    if performer == "linux":
        pairs = []
        for i in range(n):
            pair = tm.measure_planted_pair(function, cell)
            pair["run_sha256"] = _sha256(_write_json(os.path.join(out_dir, "run-%d.json" % i), pair))
            print("linux planted pair %d: clean=%.1f planted=%.1f spin=%d raise=%.1f us" % (
                i, pair["clean"]["unit_us"], pair["planted"]["unit_us"], pair["spin_us"], pair["raise_us"]))
            pairs.append(pair)
    else:
        pairs = run_body(function, cell, n, out_dir, tree=tree, planted=True)
    summary = {"function": function, "cell": cell, "performer": performer, "n": len(pairs),
               "raise_floor_share_of_spin": tm.PLANT_RAISE_FLOOR,
               "pairs": [{"spin_us": p["spin_us"], "clean_us": p["clean"]["unit_us"],
                          "planted_us": p["planted"]["unit_us"], "raise_us": p["raise_us"],
                          "raises_enough": p["raise_us"] > p["spin_us"] * tm.PLANT_RAISE_FLOOR} for p in pairs]}
    summary["every_pair_raises_enough"] = all(x["raises_enough"] for x in summary["pairs"])
    path = _write_json(os.path.join(out_dir, "plant-%s-%s.json" % (function, tm.cell_safe(cell))), summary)
    print("wrote", path)
    return summary


def main(argv):
    args = [a for a in argv[1:]]
    opts = {"rate": DEFAULT_RATE, "tag": "run", "tree": None}
    plant = "--plant" in args
    args = [a for a in args if a != "--plant"]
    pos = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--rate", "--tag", "--tree"):
            v = args[i + 1]
            opts[a[2:]] = float(v) if a == "--rate" else v
            i += 2
        else:
            pos.append(a)
            i += 1
    if len(pos) < 3 or pos[2] not in ("linux", "body"):
        print(__doc__)
        return 2
    function, cell, performer = pos[0], pos[1], pos[2]
    n = int(pos[3]) if len(pos) > 3 else MIN_RUNS
    if plant:
        measure_planted(function, cell, performer, n=n, tag=opts["tag"], tree=opts["tree"])
        print("DONE plant", function, cell, performer)
        return 0
    measure_cell(function, cell, performer, n=n, rate=opts["rate"], tag=opts["tag"], tree=opts["tree"])
    print("DONE", function, cell, performer)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
