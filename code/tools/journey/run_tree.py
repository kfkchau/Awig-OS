#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · Vocabulary is OS-architecture and regression tooling
# (a runner that replays a recorded journey tree against a program root and writes one result file per step).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""tools/journey/run_tree.py — C9-FB3 A2: THE RUNNER OVER A JOURNEY TREE.

    python3 tools/journey/run_tree.py TREE.json INSTALLER_ROOT RESULTS_DIR

Copies INSTALLER_ROOT into RESULTS_DIR (never writes in the root; RESULTS_DIR inside the root is refused), refuses
a root whose own self-check reports a defect before any walk, replays each walk the tree names through the
program's own command (`python3 -B -m prototype.walk`, a child process; this module imports nothing of the
installer, the interface is the walk's files), and writes

  RESULTS_DIR/results/<scenario>/<language>/<step>.json   exactly the keys
      class, expected_sha256, key, label, masked_cells, picture_sha256, scenario, language, step, verdict
      (sorted, LF); verdict PASS | FAIL; a step the walk did not reach is FAIL with picture_sha256 null; a step
      the walk produced that the tree does not name is FAIL with class, expected_sha256 null.
  RESULTS_DIR/SUMMARY.json and SUMMARY.txt   the counts: walks, steps, PASS and FAIL BY CLASS (INDEPENDENT and
      RECORDED, never added), the masked steps and cells, the unnamed steps; no clock, no path, so that two runs
      over an unchanged root print identical bytes.

The copy of the root made under RESULTS_DIR is removed when the run ends (the result files stay).
EXIT: 0 only when no step failed; 1 when a step failed; 2 when the tree, the root or the folder was refused.
The picture hash of a step is the tree's own (export_tree.picture_sha256): of the bytes when the mask is null,
else of the masked lines. The power cut's second walk (scenario `NAME--next-start`) is preceded by an unrecorded
run of NAME in the same language, so it opens the disk the first run left whatever the tree's order.
"""
import hashlib
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_tree as X  # noqa: E402  (one definition of the mask, the hash and the walk's files)

SAFE = re.compile(r"^[A-Za-z0-9._-]+$")
CLASSES = ("INDEPENDENT", "RECORDED")


def _is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def check_tree(tree):
    """Raises X.Refused naming the first thing the tree's frozen grammar does not allow."""
    def need(ok, text):
        if not ok:
            raise X.Refused("tree refused: " + text)
    need(isinstance(tree, dict) and sorted(tree) == ["journey_tree", "pin", "walks"], "top keys are not journey_tree, pin, walks")
    need(tree["journey_tree"] == X.GRAMMAR and _is_int(tree["journey_tree"]), "journey_tree is not %d" % X.GRAMMAR)
    pin = tree["pin"]
    need(isinstance(pin, dict) and sorted(pin) == ["installer_fingerprint_sha256", "python", "source"], "pin keys")
    need(isinstance(pin["installer_fingerprint_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", pin["installer_fingerprint_sha256"]), "pin fingerprint is not a sha256")
    need(isinstance(tree["walks"], list) and tree["walks"], "no walks")
    seen = set()
    for w in tree["walks"]:
        need(isinstance(w, dict) and sorted(w) == ["language", "scenario", "steps"], "a walk's keys")
        for field in ("scenario", "language"):
            need(isinstance(w[field], str) and SAFE.match(w[field]) is not None, "a walk's %s is not a plain name" % field)
        need((w["scenario"], w["language"]) not in seen, "walk %s %s twice" % (w["scenario"], w["language"]))
        seen.add((w["scenario"], w["language"]))
        need(isinstance(w["steps"], list) and w["steps"], "walk %s %s has no steps" % (w["scenario"], w["language"]))
        ids = set()
        for s in w["steps"]:
            need(isinstance(s, dict) and sorted(s) == ["class", "expected_sha256", "golden", "key", "label", "mask", "step"], "a step's keys")
            need(isinstance(s["step"], str) and re.fullmatch(r"[0-9]{3,}", s["step"]) is not None, "a step id")
            need(s["step"] not in ids, "step %s twice" % s["step"])
            ids.add(s["step"])
            need(s["class"] in CLASSES, "a step's class is not INDEPENDENT or RECORDED")
            need(isinstance(s["expected_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", s["expected_sha256"]), "an expected hash")
            need(isinstance(s["label"], str) and isinstance(s["key"], str), "a step's label and key")
            need(s["golden"] is None or isinstance(s["golden"], str), "a step's golden")
            m = s["mask"]
            need(m is None or (isinstance(m, list) and m and all(isinstance(c, list) and len(c) == 3 and all(_is_int(v) for v in c)
                                                              and c[0] >= 1 and 0 <= c[1] < c[2] for c in m)), "a step's mask")


def refuse_folder(results, root):
    inside = os.path.commonpath([os.path.realpath(results), os.path.realpath(root)]) == os.path.realpath(root)
    if inside:
        raise X.Refused("results folder %s lies inside the root under test" % results)
    if os.path.exists(results) and (not os.path.isdir(results) or os.listdir(results)):
        raise X.Refused("results folder %s exists and is not empty" % results)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write((json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))


def replay(tree, copy, results, timeout, say):
    """Walks every walk of the tree on the copy and writes the step files; returns the summary dict."""
    scenarios, languages, seed = X.discover(copy)
    summary = {"walks": 0, "steps": 0, "pass": 0, "fail": 0, "unnamed_fail": 0, "unreached": 0, "walk_errors": 0,
               "masked_steps": 0, "masked_cells": 0,
               "classes": {c: {"steps": 0, "pass": 0, "fail": 0} for c in CLASSES}}
    for w in tree["walks"]:
        name, language = w["scenario"], w["language"]
        base, nx = (name[:-len(X.NEXT)], True) if name.endswith(X.NEXT) else (name, False)
        if nx:
            X.run_walk(copy, base, language, False, seed, timeout, "setup")
        screens, index, note = X.run_walk(copy, base, language, nx, seed, timeout, "w")
        say("%s %s: %d screens%s" % (name, language, len(screens), " (%s)" % note if note else ""))
        summary["walks"] += 1
        summary["walk_errors"] += 1 if note else 0
        named = set()
        for s in w["steps"]:
            named.add(s["step"])
            data = screens.get(s["step"])
            picture = X.picture_sha256(data, s["mask"]) if data is not None else None
            verdict = "PASS" if picture == s["expected_sha256"] else "FAIL"
            cells = X.mask_cells(s["mask"])
            dump(os.path.join(results, "results", name, language, s["step"] + ".json"),
                 {"class": s["class"], "expected_sha256": s["expected_sha256"], "key": s["key"], "label": s["label"],
                  "masked_cells": cells, "picture_sha256": picture, "scenario": name, "language": language,
                  "step": s["step"], "verdict": verdict})
            c = summary["classes"][s["class"]]
            summary["steps"] += 1
            c["steps"] += 1
            c["pass" if verdict == "PASS" else "fail"] += 1
            summary["pass" if verdict == "PASS" else "fail"] += 1
            summary["unreached"] += 1 if data is None else 0
            summary["masked_steps"] += 1 if s["mask"] else 0
            summary["masked_cells"] += cells
        for step in sorted(set(screens) - named):
            label, key = index.get(step, (None, None))
            dump(os.path.join(results, "results", name, language, step + ".json"),
                 {"class": None, "expected_sha256": None, "key": key, "label": label, "masked_cells": 0,
                  "picture_sha256": hashlib.sha256(screens[step]).hexdigest(), "scenario": name, "language": language,
                  "step": step, "verdict": "FAIL"})
            summary["steps"] += 1
            summary["fail"] += 1
            summary["unnamed_fail"] += 1
    return summary


def summary_text(s):
    lines = ["walks %d, steps %d: PASS %d, FAIL %d" % (s["walks"], s["steps"], s["pass"], s["fail"])]
    for c in CLASSES:
        k = s["classes"][c]
        lines.append("  %-11s steps %d, PASS %d, FAIL %d" % (c, k["steps"], k["pass"], k["fail"]))
    lines.append("  MASKED      steps %d, cells %d (these steps are RECORDED)" % (s["masked_steps"], s["masked_cells"]))
    lines.append("  unreached %d, produced but not in the tree %d, walks that did not run clean %d"
                 % (s["unreached"], s["unnamed_fail"], s["walk_errors"]))
    lines.append("  root fingerprint equals the tree's pin: %s; python equals the tree's pin: %s"
                 % ("yes" if s["pin_fingerprint_matches"] else "NO", "yes" if s["pin_python_matches"] else "NO"))
    lines.append("RESULT: " + ("PASS" if s["fail"] == 0 else "FAIL"))
    return "\n".join(lines) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print("usage: run_tree.py TREE.json INSTALLER_ROOT RESULTS_DIR", file=sys.stderr)
        return 2
    tree_path, root, results = argv[0], os.path.abspath(argv[1]), os.path.abspath(argv[2])
    began = time.time()
    try:
        try:
            with open(tree_path, "rb") as f:
                raw = f.read()
            tree = json.loads(raw.decode("utf-8"))
        except (OSError, ValueError) as why:
            raise X.Refused("tree refused: cannot read %s (%s)" % (tree_path, why))
        check_tree(tree)
        if not os.path.isdir(root):
            raise X.Refused("root refused: %s is not a folder" % root)
        refuse_folder(results, root)
        os.makedirs(results, exist_ok=True)
        copy = os.path.join(results, "root-copy")
        X.copy_root(root, copy)
        try:
            defect = X.root_defect(copy)
            if defect:
                raise X.Refused("root refused: " + defect)
            summary = replay(tree, copy, results, X.WALK_TIMEOUT_S, lambda text: print(text, flush=True))
        finally:
            shutil.rmtree(copy, ignore_errors=True)
    except X.Refused as why:
        print("refused: %s" % why, file=sys.stderr)
        return 2
    with open(os.path.join(root, "prototype", "manifest.json"), "rb") as f:
        summary["pin_fingerprint_matches"] = hashlib.sha256(f.read()).hexdigest() == tree["pin"]["installer_fingerprint_sha256"]
    import platform
    summary["pin_python_matches"] = platform.python_version() == tree["pin"]["python"]
    dump(os.path.join(results, "SUMMARY.json"), summary)
    text = summary_text(summary)
    with open(os.path.join(results, "SUMMARY.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    sys.stdout.write(text)
    print("seconds %.1f" % (time.time() - began))
    return 0 if summary["fail"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
