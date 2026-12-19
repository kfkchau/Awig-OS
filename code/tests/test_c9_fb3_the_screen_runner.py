# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification · machine register.
# C9 FB3 — THE SCREEN RUNNER OVER THE INSTALLER'S JOURNEY (plan C9-FB3-THE-SCREEN-RUNNER-OVER-THE-INSTALLERS-JOURNEY,
# sha256 5a369e03...; archi :6553 Q2, :6574, :6580). The tests drive tools/journey/export_tree.py (a one-way build-time
# export of a journey tree) and tools/journey/run_tree.py (a runner that replays it and writes one result file per step)
# over a MINIATURE installer this module writes into a temp folder: a stub of the walk's output shape, a manifest
# self-check, a word file per language, scenario files (one with a power cut), goldens, and random cells on two screens.
# NON-GOAL: no offensive capability; the "plants" are one-word edits of a copy that make a regression test red. The real
# installer's run is a printed measurement in the evidence folder (A4), not an assertion here. Full declaration:
# SCOPE-STATEMENT.md.
"""C9 FB3 — A1 (the tree's byte grammar), A2 (the runner), A3 (the plants, each on a copy), A5 (nothing else moves).

Every check that must fail has a plant (L19): the export that skips the mask, a mask over a tenth, a walk with no
screens, a root without its fingerprint file, a changed word, a changed golden-covered screen, a removed scenario,
a character changed outside a mask, a source that imports the installer.
"""
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
JOURNEY = os.path.join(REPO, "tools", "journey")
EXPORT = os.path.join(JOURNEY, "export_tree.py")
RUN = os.path.join(JOURNEY, "run_tree.py")
CEILINGS = os.path.join(REPO, "planning", "evidence", "C9-FB3-THE-SCREEN-RUNNER-OVER-THE-INSTALLERS-JOURNEY",
                        "A0-ceilings.txt")
sys.dont_write_bytecode = True
sys.path.insert(0, JOURNEY)
import export_tree as X  # noqa: E402

# ---- the miniature installer -------------------------------------------------------------------------

MINI_MANIFEST = '''import hashlib
import json
import sys
from collections import namedtuple
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATH = Path("prototype") / "manifest.json"
Defect = namedtuple("Defect", "path want found")


def files():
    out = set()
    for folder, pattern in (("prototype", "*.py"), ("words", "words-*.json"), ("scenarios", "*.json")):
        for p in (ROOT / folder).glob(pattern):
            out.add(p.relative_to(ROOT).as_posix())
    return sorted(out)


def compute():
    res = {}
    for rel in files():
        h = hashlib.sha256()
        h.update(rel.encode())
        h.update((ROOT / rel).read_bytes())
        res[rel] = h.hexdigest()[:12]
    return res


def load():
    try:
        return json.loads((ROOT / PATH).read_text())["files"]
    except FileNotFoundError:
        return {}


def write():
    (ROOT / PATH).write_text(json.dumps({"files": compute()}, indent=1, sort_keys=True) + "\\n")


def check():
    want, found = load(), compute()
    for rel in sorted(set(want) | set(found)):
        if want.get(rel) != found.get(rel):
            return Defect(rel, want.get(rel), found.get(rel))
    return None


def main(argv=None):
    write()
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

MINI_WALK = '''import argparse
import json
import random
import sys
from pathlib import Path

from . import manifest

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scratch" / "walk"
SCEN = ("alpha", "beta", "cut")
LANGS = ("en", "es")


def main(argv=None):
    quirks = json.loads((ROOT / "quirks.json").read_text()) if (ROOT / "quirks.json").exists() else {}
    ap = argparse.ArgumentParser(prog="python3 -m prototype.walk")
    ap.add_argument("--scenario", choices=SCEN, required=True)
    ap.add_argument("--language", choices=LANGS, default="en")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--next-start", action="store_true")
    if quirks.get("seed"):
        ap.add_argument("--seed")
    a = ap.parse_args(argv)
    out = Path(a.out).resolve()
    if OUT.resolve() not in [out] + list(out.parents):
        print("--out must be inside %s" % OUT, file=sys.stderr)
        return 2
    w = {e["id"]: e["text"] for e in json.loads((ROOT / "words" / ("words-%s.json" % a.language)).read_text(encoding="utf-8"))["entries"]}
    scen = json.loads((ROOT / "scenarios" / (a.scenario + ".json")).read_text())
    seeded = quirks.get("seed") and not quirks.get("ignore_seed") and getattr(a, "seed", None) is not None
    rng = random.Random(a.seed) if seeded else random.SystemRandom()
    body = [w["body"]] * 8
    rows = [(0, "compass", "the installer starts", [w["title"], ""] + body),
            (1, "welcome", "Enter", [w["hello"], "machine: " + scen["scenario"], ""] + body)]
    if manifest.check() is None:
        wide = quirks.get("wide") == a.scenario
        code = " ".join("".join(rng.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(4)) for _ in range(6))
        if wide:
            code = "\\n".join("".join(rng.choice("0123456789abcdef") for _ in range(60)) for _ in range(3))
        rows.append((2, "recovery", "Enter", [w["code_intro"], "    " + code, w["hint"], ""] + body))
        rows.append((3, "log", "Enter", [w["log"], "  log head: " + "".join(rng.choice("0123456789abcdef") for _ in range(16)), ""] + body))
        target = ROOT / "scratch" / "target"
        if a.scenario == "cut":
            if a.next_start:
                last = (4, "resumed", "Enter", [w["resumed"] if (target / "cut").exists() else w["nodisk"], ""] + body)
            else:
                target.mkdir(parents=True, exist_ok=True)
                (target / "cut").write_text("cut")
                last = (4, "cut", "quit", [w["cutword"], ""] + body)
        else:
            last = (4, "end", "Enter", [w["end"], ""] + body)
        if quirks.get("flap") == a.scenario:       # one more row each time it is run on this root
            flap = ROOT / "scratch" / "flap"
            n = int(flap.read_text()) if flap.exists() else 0
            flap.parent.mkdir(parents=True, exist_ok=True)
            flap.write_text(str(n + 1))
            rows.extend([(5, "extra", "Enter", ["x"])] * n)
        rows.insert(4, last)
    else:
        print("Self-check failed. Nothing else will run.")
    folder = out / a.scenario
    if quirks.get("zero") == a.scenario:
        return 0
    folder.mkdir(parents=True, exist_ok=True)
    index = []
    for n, (phase, step, key, lines) in enumerate(rows, 1):
        (folder / ("%03d.txt" % n)).write_text("\\n".join(l.rstrip() for l in lines)+ "\\n", encoding="utf-8", newline="\\n")
        index.append("%03d.txt  phase %d %s  %s  (%s)" % (n, phase, step, step + ".x", key))
    (folder / "index.txt").write_text("walk %s, language %s, %d screens\\n" % (a.scenario, a.language, len(rows)) + "\\n".join(index) + "\\n", encoding="utf-8", newline="\\n")
    print("%d screens: %s" % (len(rows), folder))
    return 0


if __name__ == "__main__":
    sys.exit(main())
'''

WORDS = {
    "en": {"title": "Choose your language now", "hello": "Welcome to the mini installer", "body": "This line is the same on every screen of the walk.",
           "code_intro": "Write this recovery code down", "hint": "Keep it as safe as a key", "log": "The installer's log",
           "end": "All done, restart the machine", "cutword": "The power was cut here", "resumed": "Resumed from the disk",
           "nodisk": "No disk was found"},
    "es": {"title": "Elija su idioma ahora", "hello": "Bienvenido al instalador", "body": "Esta linea es igual en cada pantalla del recorrido.",
           "code_intro": "Anote este codigo de recuperacion", "hint": "Guardelo como una llave", "log": "El registro del instalador",
           "end": "Todo listo, reinicie la maquina", "cutword": "Se corto la corriente aqui", "resumed": "Se reanudo desde el disco",
           "nodisk": "No se hallo ningun disco"},
}


def write_mini(root):
    os.makedirs(os.path.join(root, "prototype"))
    os.makedirs(os.path.join(root, "words"))
    os.makedirs(os.path.join(root, "scenarios"))
    os.makedirs(os.path.join(root, "tests", "golden"))
    for name, text in (("__init__.py", ""), ("manifest.py", MINI_MANIFEST), ("walk.py", MINI_WALK)):
        with open(os.path.join(root, "prototype", name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    for lang, table in WORDS.items():
        with open(os.path.join(root, "words", "words-%s.json" % lang), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"entries": [{"id": k, "text": v} for k, v in table.items()]}, f, indent=1, ensure_ascii=False)
    for s in ("alpha", "beta", "cut"):
        doc = {"scenario": s}
        if s == "cut":
            doc["practice"] = {"power_cut": "step3"}
        with open(os.path.join(root, "scenarios", s + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f)
    run(root, "-m", "prototype.manifest")
    # goldens: the compass screen of alpha in en, and the welcome screen of alpha in en, as the program draws them
    out = os.path.join(root, "scratch", "walk", "g")
    run(root, "-m", "prototype.walk", "--scenario", "alpha", "--language", "en", "--out", out)
    shutil.copy(os.path.join(out, "alpha", "001.txt"), os.path.join(root, "tests", "golden", "compass.txt"))
    shutil.copy(os.path.join(out, "alpha", "002.txt"), os.path.join(root, "tests", "golden", "welcome-alpha.txt"))
    shutil.rmtree(os.path.join(root, "scratch"))


def run(root, *args):
    p = subprocess.run([sys.executable, "-B", *args], cwd=root, capture_output=True, text=True)
    assert p.returncode == 0, (args, p.stdout, p.stderr)
    return p.stdout


def slurp(path, mode="rb"):
    with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        return f.read()


def cli(script, *args):
    return subprocess.run([sys.executable, "-B", script, *args], capture_output=True, text=True)


def listing_hash(root):
    h = hashlib.sha256()
    for folder, dirs, files in os.walk(root):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(folder, name)
            with open(path, "rb") as f:
                h.update(os.path.relpath(path, root).encode() + b"\0" + hashlib.sha256(f.read()).digest())
    return h.hexdigest()


def copy_of(root, to):
    shutil.copytree(root, to, ignore=shutil.ignore_patterns("scratch", "__pycache__"))
    return to


def imports_installer(source):
    """True when the source imports a module of the installer (the package `prototype`)."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import) and any(n.name.split(".")[0] == "prototype" for n in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and node.level == 0 and (node.module or "").split(".")[0] == "prototype":
            return True
    return False


TMP = None
MINI = None
TREE = None            # (path, parsed) of the baseline export of the unchanged miniature


def setUpModule():
    global TMP, MINI, TREE
    TMP = tempfile.mkdtemp(prefix="fb3-test-")
    MINI = os.path.join(TMP, "mini")
    write_mini(MINI)
    path = os.path.join(TMP, "tree.json")
    p = cli(EXPORT, MINI, path)
    assert p.returncode == 0, p.stderr
    with open(path, "rb") as f:
        TREE = (path, json.loads(f.read().decode("utf-8")))


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


def run_runner(tree_path, root, name):
    results = os.path.join(TMP, "res-" + name)
    p = cli(RUN, tree_path, root, results)
    return p, results


def step_file(results, scenario, language, step):
    with open(os.path.join(results, "results", scenario, language, step + ".json"), "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def summary(results):
    with open(os.path.join(results, "SUMMARY.json"), "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def regenerate(root):
    run(root, "-m", "prototype.manifest")


def change_word(root, lang, key, new):
    path = os.path.join(root, "words", "words-%s.json" % lang)
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    for e in doc["entries"]:
        if e["id"] == key:
            e["text"] = new
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)


# ---- the mask, as arithmetic -----------------------------------------------------------------------

class TestMask(unittest.TestCase):
    def test_cells_are_one_based_lines_zero_based_offsets_end_exclusive(self):
        lines = ["abc", "defgh"]
        self.assertEqual(X.apply_mask(lines, [[2, 1, 3]]), ["abc", "d\x00\x00gh"])

    def test_widening_covers_the_whole_letter_and_digit_run(self):
        a, b = b"code AB12 end\n", b"code AB99 end\n"
        mask, nonblank = X.derive_mask([a, b])
        self.assertEqual(mask, [[1, 5, 9]], "the agreeing AB cells are inside the run and masked with it")
        self.assertEqual(nonblank, 11)
        self.assertEqual(X.picture_sha256(a, mask), X.picture_sha256(b, mask))
        c = b"codf AB77 end\n"       # one character OUTSIDE the mask differs
        self.assertNotEqual(X.picture_sha256(a, mask), X.picture_sha256(c, mask))

    def test_agreeing_runs_derive_no_mask(self):
        self.assertEqual(X.derive_mask([b"same\n", b"same\n", b"same\n"])[0], [])

    def test_mask_beyond_the_screen_cannot_be_applied(self):
        self.assertIsNone(X.picture_sha256(b"one\n", [[3, 0, 1]]))

    def test_unmasked_hash_is_the_bytes_hash(self):
        self.assertEqual(X.picture_sha256(b"x\n", None), hashlib.sha256(b"x\n").hexdigest())


# ---- A1: the tree's byte grammar ---------------------------------------------------------------

class TestA1Export(unittest.TestCase):
    def test_grammar_is_frozen_bytes(self):
        path, tree = TREE
        raw = slurp(path)
        self.assertEqual(raw, (json.dumps(tree, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
        self.assertTrue(raw.endswith(b"\n") and not raw.endswith(b"\n\n") and b"\r" not in raw)
        self.assertEqual(sorted(tree), ["journey_tree", "pin", "walks"])
        self.assertEqual(tree["journey_tree"], 1)
        self.assertEqual(sorted(tree["pin"]), ["installer_fingerprint_sha256", "python", "source"])
        with open(os.path.join(MINI, "prototype", "manifest.json"), "rb") as f:
            self.assertEqual(tree["pin"]["installer_fingerprint_sha256"], hashlib.sha256(f.read()).hexdigest())
        self.assertEqual(tree["pin"]["python"], __import__("platform").python_version())
        self.assertIsNone(tree["pin"]["source"], "the miniature is in no repository")
        for w in tree["walks"]:
            self.assertEqual(sorted(w), ["language", "scenario", "steps"])
            for s in w["steps"]:
                self.assertEqual(sorted(s), ["class", "expected_sha256", "golden", "key", "label", "mask", "step"])
                self.assertRegex(s["step"], r"^\d{3}$")

    def test_walks_are_ordered_and_the_second_walk_of_the_cut_is_named(self):
        _path, tree = TREE
        order = [(w["scenario"], w["language"]) for w in tree["walks"]]
        self.assertEqual(order, sorted(order))
        self.assertEqual(order, [("alpha", "en"), ("alpha", "es"), ("beta", "en"), ("beta", "es"), ("cut", "en"), ("cut", "es"),
                                 ("cut--next-start", "en"), ("cut--next-start", "es")])
        for w in tree["walks"]:
            self.assertEqual([s["step"] for s in w["steps"]], ["001", "002", "003", "004", "005"])

    def test_two_exports_of_one_root_are_byte_equal(self):
        a, b = os.path.join(TMP, "again-1.json"), os.path.join(TMP, "again-2.json")
        self.assertEqual(cli(EXPORT, MINI, a).returncode, 0)
        self.assertEqual(cli(EXPORT, MINI, b).returncode, 0)
        ha, hb = hashlib.sha256(slurp(a)).hexdigest(), hashlib.sha256(slurp(b)).hexdigest()
        self.assertEqual(ha, hb)
        self.assertEqual(ha, hashlib.sha256(slurp(TREE[0])).hexdigest())

    def test_the_volatile_steps_are_masked_and_only_they(self):
        _path, tree = TREE
        for w in tree["walks"]:
            for s in w["steps"]:
                if s["step"] in ("003", "004"):
                    self.assertTrue(s["mask"], (w["scenario"], w["language"], s["step"]))
                    self.assertEqual(s["class"], "RECORDED")
                    self.assertIsNone(s["golden"])
                else:
                    self.assertIsNone(s["mask"], (w["scenario"], w["language"], s["step"]))

    def test_classes_independent_only_where_a_golden_is_byte_equal(self):
        _path, tree = TREE
        indep = sorted((w["scenario"], w["language"], s["step"], s["golden"]) for w in tree["walks"] for s in w["steps"] if s["class"] == "INDEPENDENT")
        self.assertEqual(indep, [("alpha", "en", "001", "compass.txt"), ("alpha", "en", "002", "welcome-alpha.txt"),
                                 ("beta", "en", "001", "compass.txt"), ("cut", "en", "001", "compass.txt"),
                                 ("cut--next-start", "en", "001", "compass.txt")])

    def _export_with(self, quirk, name):
        root = copy_of(MINI, os.path.join(TMP, "x-" + name))
        with open(os.path.join(root, "quirks.json"), "w") as f:
            json.dump(quirk, f)
        out = os.path.join(TMP, "x-" + name + ".json")
        return cli(EXPORT, root, out), out

    def test_refusal_a_walk_with_no_screens(self):
        p, out = self._export_with({"zero": "beta"}, "zero")
        self.assertEqual(p.returncode, 2)
        self.assertIn("yields no screens", p.stderr)
        self.assertFalse(os.path.exists(out), "a refused export writes nothing")

    def test_refusal_a_mask_over_a_tenth_names_the_step(self):
        p, out = self._export_with({"wide": "gamma"}, "wide")
        self.assertEqual(p.returncode, 0, "gamma is not a scenario: the quirk touches nothing (the control)")
        p, out = self._export_with({"wide": "beta"}, "wide2")
        self.assertEqual(p.returncode, 2)
        self.assertIn("over one tenth", p.stderr)
        self.assertIn("step 003", p.stderr)
        self.assertFalse(os.path.exists(out))

    def test_refusal_three_runs_that_do_not_yield_the_same_steps(self):
        # flap adds one more row on every run of the same root, so no two of the three runs agree
        p, _out = self._export_with({"flap": "alpha"}, "flap")
        self.assertEqual(p.returncode, 2)
        self.assertIn("three runs do not yield the same steps", p.stderr)

    def test_refusal_a_root_whose_self_check_reports_a_defect(self):
        root = copy_of(MINI, os.path.join(TMP, "x-defect"))
        change_word(root, "en", "end", "changed without regenerating the fingerprint file")
        p = cli(EXPORT, root, os.path.join(TMP, "x-defect.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("self-check reports a DEFECT words/words-en.json", p.stderr)

    def test_seed_offered_means_equal_runs_and_no_mask(self):
        p, out = self._export_with({"seed": True}, "seed")
        self.assertEqual(p.returncode, 0, p.stderr)
        tree = json.loads(slurp(out).decode("utf-8"))
        self.assertTrue(all(s["mask"] is None for w in tree["walks"] for s in w["steps"]))
        root = os.path.join(TMP, "x-seed")
        res_p, res = run_runner(out, root, "seed")
        self.assertEqual(res_p.returncode, 0, res_p.stdout + res_p.stderr)
        self.assertEqual(summary(res)["masked_cells"], 0)

    def test_seed_offered_and_ignored_refuses(self):
        p, _out = self._export_with({"seed": True, "ignore_seed": True}, "seed-ignored")
        self.assertEqual(p.returncode, 2)
        self.assertIn("--seed is offered and passed, and the runs still differ", p.stderr)

    def test_plant_an_export_that_skips_the_mask_fails_the_volatile_steps_on_an_unchanged_root(self):
        _path, tree = TREE
        skipped = json.loads(json.dumps(tree))
        root = copy_of(MINI, os.path.join(TMP, "plant-skip-root"))
        n = 0
        for w in skipped["walks"]:
            base, nx = (w["scenario"][:-len(X.NEXT)], True) if w["scenario"].endswith(X.NEXT) else (w["scenario"], False)
            if nx:
                X.run_walk(root, base, w["language"], False, False, 30, "setup")
            screens, _index, _note = X.run_walk(root, base, w["language"], nx, False, 30, "one")
            for s in w["steps"]:
                if s["mask"]:
                    # what an export that skips the mask records: the hash of the ONE run it took
                    s["mask"] = None
                    s["expected_sha256"] = hashlib.sha256(screens[s["step"]]).hexdigest()
                    n += 1
        self.assertEqual(n, 16)
        path = os.path.join(TMP, "plant-skip.json")
        with open(path, "wb") as f:
            f.write(X.tree_bytes(skipped))
        p, res = run_runner(path, MINI, "plant-skip")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(summary(res)["fail"], n, "every unmasked volatile step fails on the unchanged root")
        ok, _ = run_runner(TREE[0], MINI, "plant-skip-control")
        self.assertEqual(ok.returncode, 0, "the control: the real tree over the same unchanged root passes")


# ---- A2: the runner ----------------------------------------------------------------------------

class TestA2Runner(unittest.TestCase):
    def test_unchanged_root_passes_with_one_file_per_step_and_a_summary(self):
        before = listing_hash(MINI)
        p, res = run_runner(TREE[0], MINI, "base")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(listing_hash(MINI), before, "the root under test is byte-identical after the run")
        self.assertFalse(os.path.exists(os.path.join(res, "root-copy")))
        listing = sorted(os.path.relpath(os.path.join(d, f), res) for d, _s, fs in os.walk(res) for f in fs)
        self.assertEqual(len(listing), 40 + 2)
        self.assertIn("results/cut--next-start/es/005.json", listing)
        one = step_file(res, "alpha", "en", "001")
        self.assertEqual(sorted(one), ["class", "expected_sha256", "key", "label", "language", "masked_cells", "picture_sha256", "scenario", "step", "verdict"])
        self.assertEqual((one["class"], one["verdict"], one["scenario"], one["language"], one["step"]), ("INDEPENDENT", "PASS", "alpha", "en", "001"))
        self.assertEqual(one["picture_sha256"], one["expected_sha256"])
        raw = slurp(os.path.join(res, "results", "alpha", "en", "003.json"))
        self.assertEqual(raw, (json.dumps(json.loads(raw), sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
        masked = step_file(res, "alpha", "en", "003")
        self.assertGreater(masked["masked_cells"], 0)
        self.assertEqual(masked["verdict"], "PASS", "a different random code on the screen still passes under the mask")
        s = summary(res)
        self.assertEqual((s["walks"], s["steps"], s["pass"], s["fail"]), (8, 40, 40, 0))
        self.assertEqual(s["classes"], {"INDEPENDENT": {"steps": 5, "pass": 5, "fail": 0}, "RECORDED": {"steps": 35, "pass": 35, "fail": 0}})
        self.assertEqual(s["masked_steps"], 16)
        self.assertTrue(s["pin_fingerprint_matches"] and s["pin_python_matches"])
        txt = slurp(os.path.join(res, "SUMMARY.txt"), "r")
        self.assertIn("INDEPENDENT steps 5, PASS 5, FAIL 0", txt)
        self.assertIn("RECORDED", txt)
        self.assertTrue(txt.rstrip().endswith("RESULT: PASS"))

    def test_two_runs_over_an_unchanged_root_print_identical_summary_bytes(self):
        a = run_runner(TREE[0], MINI, "twice-1")[1]
        b = run_runner(TREE[0], MINI, "twice-2")[1]
        self.assertEqual(slurp(os.path.join(a, "SUMMARY.json")), slurp(os.path.join(b, "SUMMARY.json")))

    def test_the_runner_and_the_export_import_nothing_of_the_installer(self):
        for path in (RUN, EXPORT):
            with open(path, encoding="utf-8") as f:
                self.assertFalse(imports_installer(f.read()), path)
        self.assertTrue(imports_installer("from prototype import manifest\n"), "plant: the check can fail")
        self.assertTrue(imports_installer("import prototype.walk\n"), "plant: the check can fail")
        self.assertFalse(imports_installer("import os\nfrom . import prototype\n"))

    def test_refusals_by_name(self):
        res = os.path.join(TMP, "res-refuse-inside")
        inside = os.path.join(MINI, "results-here")
        before = listing_hash(MINI)
        p = cli(RUN, TREE[0], MINI, inside)
        self.assertEqual((p.returncode, listing_hash(MINI), os.path.exists(inside)), (2, before, False))
        self.assertIn("lies inside the root under test", p.stderr)
        os.makedirs(res)
        open(os.path.join(res, "old.txt"), "w").close()
        p = cli(RUN, TREE[0], MINI, res)
        self.assertEqual(p.returncode, 2)
        self.assertIn("not empty", p.stderr)
        for name, tree in (("grammar", {"journey_tree": 2}), ("list", [1])):
            path = os.path.join(TMP, "bad-%s.json" % name)
            with open(path, "w") as f:
                json.dump(tree, f)
            p = cli(RUN, path, MINI, os.path.join(TMP, "res-bad-" + name))
            self.assertEqual(p.returncode, 2, name)
            self.assertIn("tree refused", p.stderr)
        evil = json.loads(json.dumps(TREE[1]))
        evil["walks"][0]["scenario"] = "../../escape"
        path = os.path.join(TMP, "bad-path.json")
        with open(path, "w") as f:
            json.dump(evil, f)
        p = cli(RUN, path, MINI, os.path.join(TMP, "res-bad-path"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("not a plain name", p.stderr)
        p = cli(RUN, os.path.join(TMP, "no-such-tree.json"), MINI, os.path.join(TMP, "res-bad-none"))
        self.assertEqual(p.returncode, 2)


# ---- A3: the plants, each on a copy of the installer root --------------------------------------

class TestA3Plants(unittest.TestCase):
    def _plant(self, name, edit):
        root = copy_of(MINI, os.path.join(TMP, "plant-" + name))
        edit(root)
        p, res = run_runner(TREE[0], root, "plant-" + name)
        return root, p, res

    def _failed(self, res):
        out = []
        for scenario in sorted(os.listdir(os.path.join(res, "results"))):
            for lang in sorted(os.listdir(os.path.join(res, "results", scenario))):
                for f in sorted(os.listdir(os.path.join(res, "results", scenario, lang))):
                    d = step_file(res, scenario, lang, f[:-5])
                    if d["verdict"] == "FAIL":
                        out.append((scenario, lang, d["step"], d["class"]))
        return out

    def test_a_one_word_changed_fails_exactly_the_steps_that_show_it_in_that_language_only(self):
        def edit(root):
            change_word(root, "en", "end", "All done, switch the machine off")
            regenerate(root)
        _root, p, res = self._plant("a", edit)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(self._failed(res), [("alpha", "en", "005", "RECORDED"), ("beta", "en", "005", "RECORDED")])
        self.assertEqual(summary(res)["pass"], 38)

    def test_b_a_golden_covered_screen_changed_fails_in_class_independent_and_counts_apart(self):
        def edit(root):
            change_word(root, "en", "title", "Choose your tongue now")
            regenerate(root)
        _root, p, res = self._plant("b", edit)
        self.assertEqual(p.returncode, 1)
        self.assertEqual(self._failed(res), [("alpha", "en", "001", "INDEPENDENT"), ("beta", "en", "001", "INDEPENDENT"),
                                             ("cut", "en", "001", "INDEPENDENT"), ("cut--next-start", "en", "001", "INDEPENDENT")])
        s = summary(res)
        self.assertEqual((s["classes"]["INDEPENDENT"]["fail"], s["classes"]["RECORDED"]["fail"]), (4, 0))

    def test_c_the_fingerprint_file_removed_refuses_the_root_by_name_before_any_walk(self):
        def edit(root):
            os.remove(os.path.join(root, "prototype", "manifest.json"))
        _root, p, res = self._plant("c", edit)
        self.assertEqual(p.returncode, 2)
        self.assertIn("prototype/manifest.json is absent", p.stderr)
        self.assertFalse(os.path.exists(os.path.join(res, "results")), "no walk ran")
        self.assertFalse(os.path.exists(os.path.join(res, "SUMMARY.json")))

    def test_d_a_character_outside_a_masked_span_changed_fails_while_the_span_itself_does_not(self):
        def edit(root):
            change_word(root, "en", "hint", "Keep it as safe as a keyl")
            regenerate(root)
        _root, p, res = self._plant("d", edit)
        self.assertEqual(self._failed(res), [("alpha", "en", "003", "RECORDED"), ("beta", "en", "003", "RECORDED"),
                                             ("cut", "en", "003", "RECORDED"), ("cut--next-start", "en", "003", "RECORDED")])
        for w in ("alpha", "beta"):
            self.assertGreater(step_file(res, w, "en", "003")["masked_cells"], 0)
            self.assertEqual(step_file(res, w, "en", "004")["verdict"], "PASS", "the log head's mask held through the plant")

    def test_e_a_scenario_file_removed_fails_that_scenarios_walks_as_unreached(self):
        def edit(root):
            os.remove(os.path.join(root, "scenarios", "beta.json"))
            regenerate(root)
        _root, p, res = self._plant("e", edit)
        failed = self._failed(res)
        self.assertEqual(len(failed), 10)
        self.assertTrue(all(f[0] == "beta" for f in failed))
        self.assertIsNone(step_file(res, "beta", "es", "003")["picture_sha256"])
        s = summary(res)
        self.assertEqual((s["unreached"], s["walk_errors"], s["pass"]), (10, 2, 30))

    def test_f_a_step_the_tree_does_not_name_is_a_failure(self):
        short = json.loads(json.dumps(TREE[1]))
        short["walks"][0]["steps"].pop()           # alpha en: the tree no longer names step 005
        path = os.path.join(TMP, "tree-short.json")
        with open(path, "wb") as f:
            f.write(X.tree_bytes(short))
        p, res = run_runner(path, MINI, "short")
        self.assertEqual(p.returncode, 1)
        self.assertEqual(step_file(res, "alpha", "en", "005")["verdict"], "FAIL")
        self.assertIsNone(step_file(res, "alpha", "en", "005")["class"])
        self.assertEqual(summary(res)["unnamed_fail"], 1)

    def test_g_a_walk_that_stops_at_the_self_check_leaves_the_rest_unreached(self):
        def edit(root):
            change_word(root, "en", "end", "changed, and the fingerprint file is left as it was")
        _root, p, res = self._plant("g", edit)
        self.assertEqual(p.returncode, 2, "the root's own self-check refuses it before any walk")
        self.assertIn("self-check reports a DEFECT", p.stderr)


# ---- A5: nothing else moves --------------------------------------------------------------------

class TestA5(unittest.TestCase):
    def test_the_walk_timeout_is_the_one_a0_derived(self):
        with open(CEILINGS, encoding="utf-8") as f:
            text = f.read()
        import re
        m = re.search(r"^WALK_TIMEOUT_S = (\d+)$", text, re.M)
        self.assertIsNotNone(m)
        self.assertEqual(X.WALK_TIMEOUT_S, int(m.group(1)))

    def test_the_tools_folder_holds_the_two_tools_and_no_package_marker(self):
        names = sorted(n for n in os.listdir(JOURNEY) if not n.startswith("__pycache__"))
        self.assertEqual(names, ["export_tree.py", "run_tree.py"])

    def test_the_export_never_leaves_scratch_in_the_root(self):
        before = listing_hash(MINI)
        self.assertEqual(cli(EXPORT, MINI, os.path.join(TMP, "a5.json")).returncode, 0)
        self.assertEqual(listing_hash(MINI), before)
        self.assertFalse(os.path.exists(os.path.join(MINI, "scratch")))


if __name__ == "__main__":
    unittest.main()
