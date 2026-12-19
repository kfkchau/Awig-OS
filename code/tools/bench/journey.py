# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register.
# C9 P7b — THE JOURNEY DRIVER (design/61 B6a; archi :5812, :5814). Runs tests/test_c9_p7b_journey.py's
# measure_journey() on the LINUX carrier directly (bench_linux.py's own pattern: import the test module,
# call its function), or boots Awig OS's own core over SSH into the standing lab guest, ONE NESTED QEMU AT
# A TIME (A0/stop (e)), timing the REAL boot leg HOST-SIDE from the qemu launch to the JOURNEY-BOOT-END
# serial marker the test module prints right after the world's first gate-decided act (A0/stop (d): no
# body code is ever edited for timing). Writes only into this unit's own evidence folder (never the C7-P8
# one) and reuses bench_body.py's guest plumbing (preflight/kill_strays/nested_count/seed/build_ledger/
# mkdisk), whose output path is now a parameter (default unchanged, so no other caller moves) — this tool
# passes its OWN guest scratch directory so it never shares P8's workspace. Measurement + the ADOPT/
# REFUSE/INSIDE-THE-BAND decision only (A6-equivalent): no core edit happens here; build.sh:62 is edited
# by hand, separately, ONLY if the decision commands it. Full declaration: SCOPE-STATEMENT.md.
"""C9 P7b — the journey driver.

Usage (run from the repo root):
    python3 tools/bench/journey.py linux <tag> [n]         # n>=3 Linux runs (default 3), tag e.g. o2/o3
    python3 tools/bench/journey.py body <tag> [n]          # n>=3 body boots (default 3), one at a time
    python3 tools/bench/journey.py a5 [n]                  # A5: the four numbers re-taken (n>=3 default 3)
    python3 tools/bench/journey.py decide <baseline_tag> <candidate_tag>   # apply :5812's rule to two
                                                            # already-written evidence sets, either
                                                            # performer (pass 'linux' or 'body' as a
                                                            # third arg; defaults to body)

Every write lands under planning/evidence/C9-P7b-THE-JOURNEY-AND-THE-ONE-CANDIDATE/<performer>/<tag>/.
"""

import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "src")
TESTS = os.path.join(ROOT, "tests")
for _p in (SRC, TESTS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bench_body as bb                                   # noqa: E402 — reused as-is (fence: output path only)
import test_c9_p7b_journey as jf                           # noqa: E402 — the measurement + rule module

EVID = os.path.join(ROOT, "planning", "evidence", "C9-P7b-THE-JOURNEY-AND-THE-ONE-CANDIDATE")
WD_JOURNEY = "<HOME>/p7bbench"                        # this unit's OWN guest scratch (never P8's)
RUNMOD = "test_c9_p7b_journey.TestBodyJourney"


def _seed_from(local_root, wd):
    """Seed the guest's src+tests from `local_root` instead of the real working tree (mc.ROOT) — used
    ONLY to build the -O3 CANDIDATE from the `git clone --shared` scratch copy (SAME-WINDOW RULE, :5812:
    the real repo's build.sh is edited ONLY if the candidate is ADOPTED). Baseline runs use bb.seed(),
    unchanged, straight from the real tree."""
    import subprocess
    tar = subprocess.run(["tar", "-czf", "-", "-C", local_root, "src", "tests"],
                         capture_output=True, timeout=180, check=True)
    bb.guest("rm -rf %s && mkdir -p %s" % (wd, wd), timeout=30, check=True)
    bb.guest("tar -xzf - -C %s" % wd, timeout=180, check=True, inp=tar.stdout)
    print("seeded src+tests from %s to guest:%s" % (local_root, wd))


def _evid_dir(performer, tag):
    d = os.path.join(EVID, performer, tag)
    os.makedirs(d, exist_ok=True)
    return d


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")
    return path


# ---------------------------------------------------------------------------------------------------
# LINUX — n runs in-process, exactly bench_linux.py's own pattern (import the test module, call the
# measurement function directly; no unittest indirection needed since there is one process, no boot).
# ---------------------------------------------------------------------------------------------------
def run_linux(tag, n=3):
    d = _evid_dir("linux", tag)
    figs = []
    for i in range(n):
        fig = jf.measure_journey()
        assert jf.check_journey_complete(fig), "A1: an incomplete journey figure (run %d)" % i
        _write_json(os.path.join(d, "run-%d.json" % i), fig)
        print("linux run %d: boot=%.4fs mix=%.4fs total=%.4fs" %
              (i, fig["boot_leg_s"], fig["mix_leg_s"], fig["journey_total_s"]))
        figs.append(fig)
    _write_json(os.path.join(d, "runs.json"), figs)
    return figs


# ---------------------------------------------------------------------------------------------------
# BODY — one nested boot at a time; the real boot leg timed HOST-SIDE by polling the serial log for
# JOURNEY-BOOT-END (arrival) and BODY-HALT (completion), ONE ssh round trip per poll tick.
# ---------------------------------------------------------------------------------------------------
def _boot_and_time(out, img, mib, tag, wait_s=900, wd=None):
    """Launch the body in a nested qemu (the same shell shape bench_body.boot() uses) and poll for BOTH
    markers in one ssh call per tick. Returns (boot_leg_s_or_None, serial_text, halted)."""
    wd = wd or WD_JOURNEY
    bb.kill_strays()
    n = bb.nested_count()
    assert n == 0, "a nested qemu is already running (%d) — refusing to stack boots (stop (e))" % n
    ser = "%s/serial-%s.txt" % (wd, tag)
    run = "%s/run-%s.sh" % (wd, tag)
    body = ("#!/bin/bash\npkill -9 -f 'qemu-system.*body.img' 2>/dev/null\nrm -f %s\n"
            "%s -m %d -serial file:%s -kernel %s/body.img -initrd %s/sealed.img "
            "-drive file=%s,format=raw,if=ide,index=0 </dev/null >/dev/null 2>&1\n"
            % (ser, bb.QEMU, mib, ser, out, out, img))
    launch = ("cat > %s <<'EOS'\n%sEOS\nchmod +x %s; "
              "setsid timeout --signal=TERM %d %s >/dev/null 2>&1 & sleep 1; echo launched"
              % (run, body, run, wait_s + 30, run))
    t_launch = time.time()
    bb.guest(launch, timeout=40)
    boot_leg_s = None
    deadline = t_launch + wait_s
    halted = False
    check = ("grep -q '%s' %s 2>/dev/null && echo BOOTMARK; "
             "grep -q 'BODY-HALT' %s 2>/dev/null && echo HALTMARK; true" % (jf.BOOT_MARKER, ser, ser))
    while time.time() < deadline:
        r = bb.guest(check, timeout=25)
        out_txt = r.stdout.decode(errors="replace")
        if boot_leg_s is None and "BOOTMARK" in out_txt:
            boot_leg_s = time.time() - t_launch
        if "HALTMARK" in out_txt:
            halted = True
            break
        time.sleep(3)
    r = bb.guest("cat %s 2>/dev/null; true" % ser, timeout=40)
    bb.kill_strays()
    assert bb.nested_count() == 0, "a nested qemu survived the boot — serialization broken"
    return boot_leg_s, r.stdout.decode(errors="replace").replace("\r", ""), halted


def run_body(tag, n=3, wait_s=900, mib=256, local_root=None):
    """local_root: if given, seeds the guest from THAT local tree (the -O3 scratch clone) instead of the
    real repo (bb.seed's default) — the SAME-WINDOW RULE's candidate build, never touching the real
    build.sh unless the rule ADOPTs it."""
    uname, mem = bb.preflight()
    avail = int(mem) if mem.strip().isdigit() else 0
    assert avail >= 1000, "guest available memory %s MiB < 1000 MiB floor — wait, never stack boots" % mem
    if local_root is None:
        bb.seed(wd=WD_JOURNEY)
    else:
        _seed_from(local_root, WD_JOURNEY)
    cflags_line = bb.guest("sed -n '62p' %s/src/awigos/body/build.sh" % WD_JOURNEY, timeout=15).stdout.decode(errors="replace").strip()
    print("guest build.sh:62 (as staged) -> %s" % cflags_line)
    out, buildtxt = bb.build_ledger(wd=WD_JOURNEY)
    d = _evid_dir("body", tag)
    figs = []
    for i in range(n):
        uname2, mem2 = bb.preflight()
        avail2 = int(mem2) if mem2.strip().isdigit() else 0
        assert avail2 >= 1000, "guest available memory dropped to %s MiB before run %d" % (mem2, i)
        img = bb.mkdisk("journey-%s-%d" % (tag, i), tree=True, runmod=RUNMOD, wd=WD_JOURNEY)
        boot_leg_s, serial, halted = _boot_and_time(out, img, mib, "journey-%s-%d" % (tag, i),
                                                     wait_s=wait_s, wd=WD_JOURNEY)
        assert halted, "run %d did not reach BODY-HALT within %ds:\n%s" % (i, wait_s, serial[-2000:])
        figs_on_line = None
        for line in serial.splitlines():
            idx = line.find("P7BFIG ")
            if idx >= 0:
                figs_on_line = json.loads(line[idx + len("P7BFIG "):].strip())
        assert figs_on_line is not None, "run %d: no P7BFIG marker in serial:\n%s" % (i, serial[-2000:])
        assert boot_leg_s is not None, "run %d: JOURNEY-BOOT-END marker never seen host-side" % i
        # THE REAL BOOT LEG REPLACES the interpreter-observed one (A0/stop (d)); mix_leg_s and the
        # manifest/achieved counts are the body's OWN in-process figures, untouched.
        fig = dict(figs_on_line)
        fig["boot_leg_s_interpreter_observed"] = fig.get("boot_leg_s")
        fig["boot_leg_s"] = round(boot_leg_s, 6)
        fig["journey_total_s"] = round(boot_leg_s + fig["mix_leg_s"], 6)
        fig["basis"] = dict(fig.get("basis") or {},
                            boot_leg_source="host-timed: qemu launch -> JOURNEY-BOOT-END serial marker "
                                            "(A0/stop (d), no body code edited for timing)",
                            guest_build_sh_line62=cflags_line)
        assert jf.check_journey_complete(fig), "A1: an incomplete journey figure (body run %d)" % i
        _write_json(os.path.join(d, "run-%d.json" % i), fig)
        _write_json(os.path.join(d, "serial-%d.txt.json" % i), {"serial_tail": serial[-4000:]})
        print("body run %d: boot=%.4fs mix=%.4fs total=%.4fs" %
              (i, fig["boot_leg_s"], fig["mix_leg_s"], fig["journey_total_s"]))
        figs.append(fig)
    _write_json(os.path.join(d, "runs.json"), figs)
    return figs


# ---------------------------------------------------------------------------------------------------
# A5 — THE FOUR NUMBERS, RE-TAKEN at the setting that stands (n>=3 body LEDGER boots + a light-N Linux
# side + the freestanding memory-floor sweep once), published in THIS unit's evidence folder — never
# C7-P8's. Uses the ORIGINAL p8 measurement code and the ORIGINAL runmod (test_c7_p8_numbers.
# TestBodyMeasure) unchanged; only the destination and the repetition count are this unit's own.
# ---------------------------------------------------------------------------------------------------
def run_a5(n=3, wait_s=300):
    d_body = _evid_dir("body", "a5")
    d_linux = _evid_dir("linux", "a5")

    linux_runs = []
    for i in range(n):
        figs = {
            "rows_per_sec": jf.p8.measure_rows_per_sec(jf.p8.TestBodyMeasure.BODY_N1),
            "decide_latency_us": jf.p8.measure_decide_latency(jf.p8.TestBodyMeasure.BODY_N2),
            "verify_and_proof": jf.p8.measure_verify_and_proof(jf.p8.TestBodyMeasure.BODY_N3),
        }
        _write_json(os.path.join(d_linux, "run-%d.json" % i), figs)
        print("A5 linux run %d: rows/s=%.3f decide_us=%.4f verify_cpu_s=%.4f" %
              (i, figs["rows_per_sec"]["value"], figs["decide_latency_us"]["value"],
               figs["verify_and_proof"]["value"]))
        linux_runs.append(figs)

    # the setting that stands: re-seed from the REAL tree (undoes any prior -O3 scratch seed)
    bb.seed(wd=WD_JOURNEY)
    cflags_line = bb.guest("sed -n '62p' %s/src/awigos/body/build.sh" % WD_JOURNEY, timeout=15).stdout.decode(errors="replace").strip()
    print("A5 guest build.sh:62 (as staged) -> %s" % cflags_line)
    out, _ = bb.build_ledger(wd=WD_JOURNEY)
    body_runs = []
    for i in range(n):
        bb.preflight()
        img = bb.mkdisk("a5-%d" % i, tree=True, runmod="test_c7_p8_numbers.TestBodyMeasure", wd=WD_JOURNEY)
        serial, halted = bb.boot(out, img, 256, "a5-%d" % i, initrd=True, wait_s=wait_s, wd=WD_JOURNEY)
        assert halted, "A5 body run %d did not halt within %ds" % (i, wait_s)
        figs = bb.parse_figs(serial)
        assert {"rows_per_sec", "decide_latency_us", "verify_and_proof"}.issubset(figs), \
            "A5 body run %d missing figures: %s" % (i, sorted(figs))
        for name, fig in figs.items():
            fig["basis"] = dict(fig.get("basis") or {}, guest_build_sh_line62=cflags_line)
        _write_json(os.path.join(d_body, "run-%d.json" % i), figs)
        print("A5 body run %d: rows/s=%.3f decide_us=%.4f verify_cpu_s=%.4f" %
              (i, figs["rows_per_sec"]["value"], figs["decide_latency_us"]["value"],
               figs["verify_and_proof"]["value"]))
        body_runs.append(figs)

    # #4 memory floor: the body's bracketing sweep (once — a floor bracket, not a repeated timing) +
    # a Linux RSS baseline (once — Linux has no boot-RAM floor, p8.measure_chained_append_floor_linux).
    body_sweep = None
    try:
        out_free = bb.build_freestanding(wd=WD_JOURNEY)
        grid = []
        for mib in bb.SWEEP_GRID_MIB:
            img = bb.mkdisk("a5-free-%d" % mib, tree=False, wd=WD_JOURNEY)
            serial, halted = bb.boot(out_free, img, mib, "a5-free-%d" % mib, initrd=False, wait_s=90, wd=WD_JOURNEY)
            acts_pass = ("ACTS: PASS" in serial) or ("ACTS: PERSISTED" in serial)
            green = bool(halted and acts_pass)
            grid.append({"mib": mib, "green": green})
            print("A5 sweep -m %d -> %s" % (mib, "GREEN" if green else "RED"))
            greens = [g["mib"] for g in grid if g["green"]]
            if greens and any((not g["green"]) and g["mib"] < min(greens) for g in grid):
                break
        body_sweep = {"grid": grid}
        _write_json(os.path.join(d_body, "memory_sweep.json"), body_sweep)
    except Exception as e:
        body_sweep = {"owed": True, "reason": str(e)}
        _write_json(os.path.join(d_body, "memory_sweep.json"), body_sweep)

    linux_mem = jf.p8.measure_chained_append_floor_linux(5000)
    _write_json(os.path.join(d_linux, "memory_floor.json"), linux_mem)
    print("A5 linux memory_floor: %s %s" % (linux_mem["value"], linux_mem["unit"]))

    return {"linux_runs": linux_runs, "body_runs": body_runs, "body_sweep": body_sweep,
            "linux_memory_floor": linux_mem}


# ---------------------------------------------------------------------------------------------------
# THE DECISION — read two already-written run sets and apply :5812's rule.
# ---------------------------------------------------------------------------------------------------
def _as_arrays(figs):
    return {"boot_leg_s": [f["boot_leg_s"] for f in figs],
            "mix_leg_s": [f["mix_leg_s"] for f in figs],
            "journey_total_s": [f["journey_total_s"] for f in figs]}


def decide_from_evidence(performer, baseline_tag, candidate_tag):
    bpath = os.path.join(EVID, performer, baseline_tag, "runs.json")
    cpath = os.path.join(EVID, performer, candidate_tag, "runs.json")
    with open(bpath, encoding="utf-8") as f:
        bfigs = json.load(f)
    with open(cpath, encoding="utf-8") as f:
        cfigs = json.load(f)
    assert len(bfigs) >= 3 and len(cfigs) >= 3, "the rule needs n>=3 on each side (:5812)"
    baseline, candidate = _as_arrays(bfigs), _as_arrays(cfigs)
    verdict, info = jf.decide(baseline, candidate)
    out = {"performer": performer, "baseline_tag": baseline_tag, "candidate_tag": candidate_tag,
          "verdict": verdict, "info": info,
          "baseline_band": jf.band_of(baseline["journey_total_s"]),
          "baseline_mean": statistics.fmean(baseline["journey_total_s"]),
          "candidate_mean": statistics.fmean(candidate["journey_total_s"])}
    _write_json(os.path.join(EVID, performer, "VERDICT-%s-vs-%s.json" % (baseline_tag, candidate_tag)), out)
    print(json.dumps(out, indent=2, sort_keys=True))
    return out


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else None
    if what == "linux":
        tag = sys.argv[2]
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        run_linux(tag, n)
    elif what == "body":
        tag = sys.argv[2]
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        run_body(tag, n)
    elif what == "a5":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
        run_a5(n)
    elif what == "decide":
        baseline_tag, candidate_tag = sys.argv[2], sys.argv[3]
        performer = sys.argv[4] if len(sys.argv) > 4 else "body"
        decide_from_evidence(performer, baseline_tag, candidate_tag)
    else:
        print(__doc__)
        sys.exit(2)
    print("DONE", what)
