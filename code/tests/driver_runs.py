# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a helper the driver-pinning test modules share: it reads the figures of the driver's outputs from the one committed baseline file and gives a module the output folder of a
# configuration of that file, running the driver only when no run of the same key exists in the scratch cache). HOST ONLY: scratch copies, no guest, no boot; the real pack and the held world are only read; the cache is never the record. NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""driver_runs.py - THE SHARED RUN AND THE FIGURES FILE (AWIG-RR1O).

    import driver_runs as DR
    DR.figure("round-byref", "held-candidate", "sha256")           the committed figure (a string); DR.figure_int(...) the same as an int; DR.sha16(...) its 16-mark prefix
    DR.switches("round-byref-ten-rr1e")                            the switch set the configuration's row holds (a tuple), or None when it is '-' or 'default'
    DR.run("round-byref") -> (output folder, small result dict)    the driver's output of that configuration, ONE run per key per tree state, shared by every module

THE KEY of a run is the sha256 of: the sha256 of every file of tools/refound/ (the driver and every tool it loads), the sha256 of each input the driver reads (the pack, the held world, the filed stream, the driver's default input files), and the configuration's exact
flags, switch set and literal-step setting. A change of one byte of a driver file, an input or a flag makes a new key and a fresh run; a run is never read under a key it was not made under. The cache lives in the system temporary folder, outside the repository, and is
never read as the record: the committed file is the record, and the run is compared with it by the module that reads it. A module that plants a fault builds and runs its own copy and does not use this helper. The helper's own log (cache folder / helper.log) names each run
with its key and whether it was made or reused.

THE CACHE FOLDER <tmp>/awigos-rr1o-driver-runs/<key>/ holds run/ (the driver's output folder) and small.json (the checks, the red count and the ranges the modules read), written beside the key and renamed into place under a lock, so a second module that asks for the
same key waits and then reads. A finished run carries a manifest of the sha256 of its files; a reuse that finds a file changed remakes the run.
"""
import fcntl
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
CACHE = os.path.join(tempfile.gettempdir(), "awigos-rr1o-driver-runs")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


RB = _load("awigos_rr1o_rebaseline_for_tests", os.path.join(TOOLS, "rebaseline.py"))
BASELINE = os.environ.get("AWIGOS_RR1O_BASELINE") or RB.BASELINE          # the env name is for the plant of the baseline's own test module: a copy of the file with one figure changed
_CONFIGS, _FIGS = RB.read_baseline(BASELINE)
_BY_NAME = dict((c["name"], c) for c in _CONFIGS)


def config(name):
    if name not in _BY_NAME:
        raise KeyError("%s is not a configuration of %s" % (name, BASELINE))
    return dict(_BY_NAME[name])


def names():
    return [c["name"] for c in _CONFIGS]


def figure(name, output, fig):
    """The committed figure of a configuration's output, as the string the file holds."""
    config(name)
    for o, f, v in _FIGS[name]:
        if (o, f) == (output, fig):
            return v
    raise KeyError("%s has no figure %s %s" % (name, output, fig))


def figure_int(name, output, fig):
    return int(figure(name, output, fig))


def sha16(name, output):
    return figure(name, output, "sha256")[:16]


PINS_FILE = os.path.join(HERE, "baselines", "INPUT-PINS.tsv")


def pin(name):
    """The committed value of an INPUT PIN (a string), read by name from tests/baselines/INPUT-PINS.tsv (columns name, value, pins), or from the file AWIGOS_INPUT_PINS names when
    that is set (the plant of a module whose pin is changed in a copy). An input pin is typed once, in that file; a module that needs the pack's hash, the held world's hash or an id floor reads it here."""
    path = os.environ.get("AWIGOS_INPUT_PINS") or PINS_FILE
    with open(path, encoding="utf-8") as fh:
        rows = [l.split("\t") for l in fh.read().split("\n")[1:] if l]
    for r in rows:
        if r[0] == name:
            return r[1]
    raise KeyError("%s is not a pin of %s" % (name, path))


def switches(name):
    sw = config(name)["switches"]
    return None if sw in ("-", "default") else tuple(sw.split(","))


def _file_sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def key_of(name):
    """The sha256 key of a configuration's run at this tree state."""
    c = config(name)
    parts = []
    for fn in sorted(os.listdir(TOOLS)):
        if fn.endswith(".py") or fn.endswith(".tsv"):
            parts.append("tool %s %s" % (fn, _file_sha(os.path.join(TOOLS, fn))))
    for label, path in (("pack", RB.PACK), ("held", RB.HELD_WORLD), ("stream", RB.STREAM)):
        parts.append("input %s %s" % (label, _file_sha(path)))
    nf = RB.driver_module()
    defaults = getattr(nf, "DEFAULTS", {})
    for k in sorted(defaults):
        p = defaults[k]
        if isinstance(p, str) and os.path.isfile(p):
            parts.append("input %s %s" % (k, _file_sha(p)))
    evid = os.path.join(REPO, "planning", "evidence")
    t2 = sorted(d for d in os.listdir(evid) if d.startswith("AWIG-REFOUND-C4-"))
    for d in t2:
        p = os.path.join(evid, d, "TABLE-2-DECIDES-NOTHING.tsv")
        if os.path.isfile(p):
            parts.append("input table2 %s" % _file_sha(p))
    parts.append("helper %s" % _file_sha(os.path.abspath(__file__)))          # NOTE[RR1O] a change of this helper makes a new key
    parts.append("config %s | %s | %s" % (c["flags"], c["switches"], c["step"]))
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _log(text):
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "helper.log"), "a", encoding="utf-8") as fh:
        fh.write("%s pid %d %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), os.getpid(), text))


def _small(res):
    """What the pinning modules read of a run that is not a file: the checks, the red count, the ranges, the literal step's ledger flag, and the two process states the run must leave (the lift's CHAIN_PARTS and every round switch of the table tool, read in the process that ran it)."""
    nf = RB.driver_module()
    names = sorted(set(nf.ROUND_SWITCHES) | set(nf.tg.TH1_SWITCHES))
    return {"checks": [[n, (None if ok is None else bool(ok)), list(ls)] for n, ok, ls in res["checks"]], "red": res["red"], "build_ranges": dict((k, list(v)) for k, v in res["build"]["ranges"].items()),
            "held_ranges": dict((k, list(v)) for k, v in dict(getattr(res["ctx"], "held_ranges", {})).items()), "lit": bool((res["held"] or {}).get("lit")),
            "chain_parts_after": [list(x) for x in nf.L.CHAIN_PARTS], "switches_after": dict((k, bool(getattr(nf.tg, k))) for k in names)}


def _manifest(out):
    """The sha256 of every file of a run's folder except the blobs (their names are listed): a run that a module changed is not read again."""
    m = {}
    for r, ds, fs in os.walk(out):
        rel = os.path.relpath(r, out)
        if rel == "blobs" or rel.startswith("blobs" + os.sep):
            m[rel] = sorted(fs)
            continue
        for f in sorted(fs):
            m[os.path.join(rel, f)] = _file_sha(os.path.join(r, f))
    return m


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run(name):
    """-> (the output folder of the configuration's run, its small result dict). One run per key per tree state; later calls and other modules read it."""
    c = config(name)
    key = key_of(name)
    os.makedirs(CACHE, exist_ok=True)
    final = os.path.join(CACHE, key)
    with open(os.path.join(CACHE, key + ".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            if os.path.isfile(os.path.join(final, "small.json")) and not (os.path.isfile(os.path.join(final, "manifest.json")) and _manifest(os.path.join(final, "run")) == _read_json(os.path.join(final, "manifest.json"))):
                _log("RUN %s key %s manifest missing or differs: remade" % (name, key[:16]))
                shutil.rmtree(final, ignore_errors=True)
            if not os.path.isfile(os.path.join(final, "small.json")):
                work = tempfile.mkdtemp(prefix=key[:12] + "-", dir=CACHE)
                try:
                    out, res, _calls = RB.run_driver_config(dict(c, kind="driver", lift=False), work)
                    with open(os.path.join(work, "small.json"), "w", encoding="utf-8") as fh:
                        json.dump(_small(res), fh)
                    with open(os.path.join(work, "manifest.json"), "w", encoding="utf-8") as fh:
                        json.dump(_manifest(out), fh)          # NOTE[RR1O] the files stay writable (a plant copies a run's folder and writes into the copy); a reuse checks them against this manifest
                    shutil.rmtree(final, ignore_errors=True)
                    os.rename(work, final)
                    _log("RUN %s key %s made" % (name, key[:16]))
                finally:
                    shutil.rmtree(work, ignore_errors=True)
            else:
                _log("RUN %s key %s reused" % (name, key[:16]))
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
    with open(os.path.join(final, "small.json"), encoding="utf-8") as fh:
        small = json.load(fh)
    small["chain_parts_after"] = tuple(tuple(x) for x in small["chain_parts_after"])
    small["checks"] = [(n, ok, ls) for n, ok, ls in small["checks"]]
    return os.path.join(final, "run"), small


def pins(inline=None, byref=None, held=None):
    """The dict of hashes a pinning module compares a run with, read from the committed file: inline_cs and pack_ns from the inline configuration, byref_cs from the by-reference configuration, held_cs and held_ns from the held configuration."""
    d = {}
    if inline:
        d["inline_cs"] = figure(inline, "pack-candidate", "sha256")
        d["pack_ns"] = figure(inline, "pack-names", "sha256")
    if byref:
        d["byref_cs"] = figure(byref, "pack-candidate", "sha256")
        if not inline:
            d["pack_ns"] = figure(byref, "pack-names", "sha256")
    if held:
        d["held_cs"] = figure(held, "held-candidate", "sha256")
        d["held_ns"] = figure(held, "held-names", "sha256")
    return d


def held_pin(name):
    """{'cs', 'ns', 'lines', 'names'} of a configuration's held candidate and names file, from the file."""
    return {"cs": figure(name, "held-candidate", "sha256"), "ns": figure(name, "held-names", "sha256"), "lines": figure_int(name, "held-candidate", "lines"), "names": figure_int(name, "held-names", "lines")}


def switch_list(name):
    """The switch list of a configuration's round as the file holds it (the driver's own list at the run, or the explicit set of the row)."""
    return tuple(figure(name, "driver", "round_switches").split(","))
