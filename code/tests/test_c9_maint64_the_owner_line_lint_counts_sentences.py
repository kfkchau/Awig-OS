# Awig OS provenance · FRAME: working-method · CORPUS-CLASS: engine-tests · machine register. Vocabulary is plain tooling (a draft-checking script that refuses a text addressed to the owner
# by rule gains a sentence count, a clause-length limit, a sentence-length cap, a filing-number rule that lets a bracket-after through, and one exception for the sentence the standard
# itself prescribes). HOST ONLY: scratch copies of one small script, scratch transcripts; no guest, no ssh, no boot. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-64 - THE OWNER-LINE LINT COUNTS SENTENCES, LENGTH AND FILING NUMBERS: tools/comms/owner_line_lint.py.
(planning/exec/C9-MAINT-64-THE-OWNER-LINE-LINT-COUNTS-SENTENCES-LENGTH-AND-FILING-NUMBERS.md, plan sha256
b6fa18822a265957497071504d8a92fbe4c0c0e31cac100bef3277c2ddb85aec, read as ruled at board :7950 (mtr) and :7952 (archi, concurrence, no new hash). The binding read for
tests/suite_classes.py is the tool's path: tools/comms/owner_line_lint.py.)

THE READING OF :7950, WHICH THIS MODULE HOLDS THE TOOL TO: the length rule counts PER CLAUSE (a clause ends at a full stop, ? or !, a ' / ' or an em dash; over 25 words refuses);
the because / so that / which / although / whereas rule reads per clause over 15 words; the sentence COUNT stays at full stops with three the ceiling; a sentence (the text between
full stops whatever its slashes and dashes) over 50 words refuses. Every expected value is written by hand from the plan (rule 16).

  T0  static: the plant terms each occur exactly once in the tool's source; the tool still exposes `lint`.
  T1  THE PROBES: g1 to g4 each exit 1 with a hit naming the sentence count or the length; p1 to p4 each exit 0 (read from planning/method/OWNER-LINT-PROBES-2026-10-23/, never written).
  T2  CRAFTED CASES: 3 sentences pass and 4 refuse; a 26-word clause refuses and a 25-word one passes; a 51-word sentence of clauses each under 26 words refuses and a 50-word one passes;
      e.g., i.e., vs., v0.35 and 7.5 do not split a sentence; a table block, a dot-line block, a header and a fence are not counted; a board number in a bracket passes and outside refuses;
      "You have nothing to do." passes alone and refuses beside another sentence; an ASKED line (or --asked) lifts only the sentence cap and prints the marker; a 16-word clause holding a
      joining word refuses and a 10-word one passes.
  T3  THE GOLD STILL PASSES: Keys, Boot self-check and Signing law (verbatim from planning/method/OWNER-COMMS-STANDARD.md) pass, each one full-stop sentence.
  T4  THE OLD PATTERNS STAND: one crafted case per pattern the plan names (every pattern but the board tag and the sign-off sentence) plus the paragraph and dot-line limits.
  T5  THE GATE STILL IMPORTS: tools/comms/owner_stop_gate.py loads `lint`; its main allows a clean crafted turn and blocks a refused one.
  T6  PLANTS, each the live tool's source with ONE term changed (asserted to occur once), each run once on the real check before it was believed
      (planning/evidence/C9-MAINT-64-*/A2-plants-first-run.txt): 1 the sentence cap raised to 99, 2 the clause rule removed, 3 the abbreviation guard removed, 4 the bracket exemption
      widened to any text, 5 the ASKED exception always on, 6 the 50-word sentence cap removed.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LINT = os.path.join(REPO, "tools", "comms", "owner_line_lint.py")
GATE = os.path.join(REPO, "tools", "comms", "owner_stop_gate.py")
PROBES = os.path.join(REPO, "planning", "method", "OWNER-LINT-PROBES-2026-10-23")
STANDARD = os.path.join(REPO, "planning", "method", "OWNER-COMMS-STANDARD.md")

_N = [0]
SCRATCH = []          # every scratch folder this module makes; removed in tearDownModule


def load(path):
    _N[0] += 1
    spec = importlib.util.spec_from_file_location("owner_line_lint_under_test_%d" % _N[0], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = load(LINT)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def words(n):
    """n plain words ('lamp'), no banned word among them."""
    return " ".join(["lamp"] * n)


def run_cli(args, text, path=LINT):
    p = subprocess.run([sys.executable, path] + list(args), input=text, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout


# the three gold texts, verbatim from the standard (T3 also checks they are there)
KEYS = ("each record row is the actor action object target / the key machinery generates a record-unique signature based on the entity secret 'id card' "
        "and the unique record being accepted to append / this signature only has pattern-based connection, not an identical password.")
BOOT = ("system started a master session (between turn on and off) / it knows it is sane and not crazy / the core record is correct / "
        "the disk-stored derived views are correct.")
SIGNING = ("live identity from channel is transferred to stored identity record — transferring trust of info from live to static — identity has to be verified "
           "in information form, and information can only operate by the entity who can drive changes.")

THREE = "The lamp is red. The desk is blue. The mat is green."
FOUR = THREE + " The pen is black."
SLASH51 = words(25) + " / " + words(25) + "."          # 51 whitespace tokens, two clauses of 25
SLASH50 = words(25) + " / " + words(24) + "."          # 50 tokens
ABBREV = "One lamp, e.g. a red one. Two lamps at v0.35 hold. Three lamps, i.e. the set, hold 7.5 units."


def joined_clause(joiner, total):
    head = "The mat is red %s " % joiner
    n = total - len(head.split())
    s = head + words(n) + "."
    assert len(s.split()) == total, (joiner, len(s.split()))
    return s


def hit_text(hits):
    return " | ".join("%s :: %s" % (tok, why) for _, tok, why in hits)


class T0Static(unittest.TestCase):
    def test_tool_exposes_lint_and_plant_terms_occur_once(self):
        self.assertTrue(callable(L.lint))
        src = read(LINT)
        for term in PLANTS.values():
            self.assertEqual(src.count(term[0]), 1, term[0])


class T1Probes(unittest.TestCase):
    def test_g_files_refused_with_a_count_or_length_hit_and_p_files_pass(self):
        gs = sorted(f for f in os.listdir(PROBES) if re.match(r"g[1-4]-.*\.txt$", f))
        ps = sorted(f for f in os.listdir(PROBES) if re.match(r"p[1-4]-.*\.txt$", f))
        self.assertEqual(len(gs), 4)
        self.assertEqual(len(ps), 4)
        for f in gs:
            rc, out = run_cli([os.path.join(PROBES, f)], "")
            self.assertEqual(rc, 1, f)
            self.assertRegex(out, r"\d+ sentences|clause of \d+ words|sentence of \d+ words", f)
        for f in ps:
            rc, out = run_cli([os.path.join(PROBES, f)], "")
            self.assertEqual(rc, 0, (f, out))

    def test_g2_the_hole_is_caught_by_the_sentence_count(self):
        text = read(os.path.join(PROBES, [f for f in os.listdir(PROBES) if f.startswith("g2-")][0]))
        hits = L.lint(text)
        self.assertTrue(any(re.fullmatch(r"\d+ sentences", tok) for _, tok, _ in hits), hit_text(hits))


class T2Crafted(unittest.TestCase):
    def test_three_pass_four_refuse(self):
        self.assertEqual(L.lint(THREE), [])
        hits = L.lint(FOUR)
        self.assertEqual([tok for _, tok, _ in hits], ["4 sentences"])

    def test_clause_26_refuses_25_passes(self):
        self.assertEqual(L.lint(words(25) + "."), [])
        hits = L.lint(words(26) + ".")
        self.assertEqual(len(hits), 1, hit_text(hits))
        self.assertIn("clause of 26 words", hits[0][1])

    def test_sentence_over_50_refuses_50_passes(self):
        self.assertEqual(len(SLASH51.split()), 51)
        self.assertEqual(len(SLASH50.split()), 50)
        self.assertEqual(L.lint(SLASH50), [])
        hits = L.lint(SLASH51)
        self.assertEqual(len(hits), 1, hit_text(hits))
        self.assertIn("sentence of 51 words", hits[0][1])

    def test_abbreviations_versions_and_numbers_do_not_split(self):
        self.assertEqual(L.sentence_count(ABBREV), 3)
        self.assertEqual(L.lint(ABBREV), [])
        self.assertEqual(L.sentence_count("Compare a lamp vs. a desk."), 1)
        self.assertEqual(L.sentence_count("It runs at v0.35 and 7.5 units."), 1)
        # a real stop after a number still ends a sentence
        self.assertEqual(L.sentence_count("It holds 7.5. Next one."), 2)
        self.assertEqual(L.sentence_count("Is it red? It is red! Fine."), 3)

    def test_table_dot_header_fence_are_not_counted(self):
        table = "| Item. Two. Three. | Value. Four. Five. |\n|---|---|"
        dots = "- First fact. Second fact. Third fact.\n- Fourth fact. Fifth fact."
        header = "## Topic one. Topic two. Topic three. Topic four."
        fence = "```\nOne. Two. Three. Four. Five.\n```"
        for name, block in (("table", table), ("dots", dots), ("header", header), ("fence", fence)):
            text = THREE + "\n\n" + block
            self.assertEqual(L.sentence_count(text), 3, name)
        self.assertEqual(L.lint(THREE + "\n\n" + dots), [])
        self.assertEqual(L.lint(THREE + "\n\n" + fence), [])
        # the same sentences as plain prose are counted
        self.assertEqual(L.sentence_count("One lamp. Two lamps. Three lamps. Four lamps. Five lamps."), 5)

    def test_board_number_in_a_bracket_passes_outside_refuses(self):
        self.assertEqual(L.lint("The lamp is red (board :7893)."), [])
        self.assertEqual(L.lint("The lamp is red [board :7893]."), [])
        hits = L.lint("Board :7893 holds.")
        self.assertEqual(len(hits), 1, hit_text(hits))
        self.assertEqual(hits[0][1], ":7893")
        self.assertEqual(len(L.lint("Board :7893 holds (board :7893).")), 1)
        self.assertEqual(len(L.lint("The lamp is red (board 7893) and :7894 too.")), 1)

    def test_you_have_nothing_to_do_alone_passes_beside_prose_refuses(self):
        self.assertEqual(L.lint("You have nothing to do."), [])
        self.assertEqual(L.lint("You have nothing to do."), L.lint("You have nothing to do.\n"))
        hits = L.lint("The lamp is red. You have nothing to do.")
        self.assertEqual(len(hits), 1, hit_text(hits))
        self.assertEqual(hits[0][1], "You have nothing to do")
        self.assertEqual(len(L.lint("You have nothing to do with the lamp.")), 1)
        self.assertEqual(len(L.lint("You have nothing to do.\n\nThe lamp is red.")), 1)

    def test_asked_line_lifts_only_the_sentence_cap_and_prints_the_marker(self):
        self.assertEqual(len(L.lint(FOUR)), 1)
        for w in L.ASKED_WORDS:
            text = "ASKED: %s\n%s" % (w, FOUR)
            self.assertEqual(L.lint(text), [], w)
            rc, out = run_cli([], text)
            self.assertEqual(rc, 0)
            self.assertIn("ASKED marker: %s" % w, out)
        rc, out = run_cli(["--asked", "why"], FOUR)
        self.assertEqual(rc, 0)
        self.assertIn("ASKED marker: why", out)
        rc, out = run_cli([], FOUR)
        self.assertEqual(rc, 1)
        self.assertNotIn("ASKED marker", out)
        # a word outside the set is no marker: it is prose, and the four sentences still refuse
        rc, out = run_cli([], "ASKED: what\n" + FOUR)
        self.assertEqual(rc, 1)
        self.assertNotIn("ASKED marker", out)
        rc, out = run_cli(["--asked", "what"], FOUR)
        self.assertEqual(rc, 2)
        # the exception lifts only the count: a 26-word clause and a 51-word sentence still refuse
        self.assertEqual(len(L.lint("ASKED: why\n" + words(26) + ".")), 1)
        self.assertEqual(len(L.lint("ASKED: list\n" + SLASH51)), 1)
        # the marker line is read only as the first non-empty line
        self.assertEqual(len(L.lint(THREE + "\nASKED: why\n" + "The pen is black.")), 1)

    def test_joining_word_clause_over_15_refuses_short_one_passes(self):
        for j in ("because", "so that", "which", "although", "whereas"):
            hits = L.lint(joined_clause(j, 16))
            self.assertEqual(len(hits), 1, (j, hit_text(hits)))
            self.assertIn("cut it into two sentences", hits[0][2])
            self.assertEqual(L.lint(joined_clause(j, 10)), [], j)
        # 16 words with no joining word is under the 25-word clause limit and passes
        self.assertEqual(L.lint("The mat is red " + words(12) + "."), [])
        # read per clause: a joining word in a short clause beside another short clause passes
        self.assertEqual(L.lint(joined_clause("because", 10)[:-1] + " / " + words(10) + "."), [])


class T3Gold(unittest.TestCase):
    def test_gold_texts_are_verbatim_in_the_standard_and_pass(self):
        std = re.sub(r"\s+", " ", read(STANDARD))
        for name, g in (("keys", KEYS), ("boot", BOOT), ("signing", SIGNING)):
            self.assertIn(re.sub(r"\s+", " ", g), std, name)
            self.assertEqual(L.sentence_count(g), 1, name)
            self.assertEqual(L.lint(g), [], name)
            rc, out = run_cli([], g)
            self.assertEqual(rc, 0, name)
        self.assertEqual(len(KEYS.split()), 43)
        self.assertEqual(len(BOOT.split()), 32)
        self.assertEqual(len(SIGNING.split()), 40)


class T4OldPatterns(unittest.TestCase):
    CASES = [(0, "The seam holds."), (1, "The floor holds."), (3, "EP-41 holds."), (4, "My recommendation is the lamp."),
             (5, "That is your call."), (6, "This is the irreversible step."), (7, "That stays yours to decide.")]

    def test_each_old_pattern_still_refuses(self):
        for idx, text in self.CASES:
            why = L.BANNED[idx][1]
            hits = L.lint(text)
            self.assertIn(why, [w for _, _, w in hits], text)

    def test_paragraph_and_dot_line_limits_stand(self):
        self.assertTrue(any("3 paragraphs" in t for _, t, _ in L.lint("One lamp.\n\nTwo lamps.\n\nThree lamps.")))
        big = " ".join(["Lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp lamp."] * 3)
        self.assertTrue(any("paragraph 1: 72 words" in t for _, t, _ in L.lint(big)))
        dot = "- " + words(31)
        self.assertTrue(any("dot line: 32 words" in t for _, t, _ in L.lint(dot)))


class T5Gate(unittest.TestCase):
    def _turn(self, text):
        d = tempfile.mkdtemp(prefix="maint64-gate-")
        SCRATCH.append(d)
        tp = os.path.join(d, "t.jsonl")
        with open(tp, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "user", "message": {"role": "user", "content": "go"}}) + "\n")
            f.write(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}) + "\n")
        rc, out = run_cli([], json.dumps({"transcript_path": tp, "stop_hook_active": False}), GATE)
        return rc, out

    def test_gate_imports_lint_and_allows_clean_blocks_refused(self):
        spec = importlib.util.spec_from_file_location("owner_stop_gate_under_test", GATE)
        sys.path.insert(0, os.path.dirname(GATE))
        try:
            gm = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gm)
        finally:
            sys.path.pop(0)
        self.assertTrue(callable(gm.lint))
        rc, out = self._turn(THREE)
        self.assertEqual((rc, out.strip()), (0, ""))
        rc, out = self._turn(FOUR)
        self.assertEqual(rc, 0)
        d = json.loads(out)
        self.assertEqual(d["decision"], "block")
        self.assertIn("4 sentences", d["reason"])


# ---- T6 PLANTS: (term in the tool's source, its replacement)
PLANTS = {
    1: ("SENTENCE_CAP = 3", "SENTENCE_CAP = 99"),
    2: ("CLAUSE_WORDS = 25", "CLAUSE_WORDS = 999"),
    3: ("(?:e\\.g|i\\.e|vs)$", "(?:zzznever)$"),
    4: ("return depth > 0", "return True"),
    5: ("marker = asked_marker(text, asked)", "marker = 'why'"),
    6: ("SENTENCE_WORDS = 50", "SENTENCE_WORDS = 9999"),
}


def plant_module(n):
    src = read(LINT)
    old, new = PLANTS[n]
    assert src.count(old) == 1, (n, old, src.count(old))
    d = tempfile.mkdtemp(prefix="maint64-plant%d-" % n)
    SCRATCH.append(d)
    p = os.path.join(d, "owner_line_lint.py")
    with open(p, "w", encoding="utf-8") as f:
        f.write(src.replace(old, new))
    return load(p)


G2 = read(os.path.join(PROBES, "g2-what-is-after.txt"))


def w1(m):   # the sentence cap holds: four sentences refuse, and g2 carries a sentence-count hit
    return bool(m.lint(FOUR)) and any(re.fullmatch(r"\d+ sentences", t) for _, t, _ in m.lint(G2))


def w2(m):   # the clause rule holds: 26-word clause refuses
    return bool(m.lint(words(26) + "."))


def w3(m):   # the abbreviation guard holds: e.g., i.e., v0.35 and 7.5 do not split
    return m.lint(ABBREV) == []


def w4(m):   # the bracket exemption is only for a bracket: "Board :7893 holds" refuses
    return bool(m.lint("Board :7893 holds."))


def w5(m):   # the ASKED exception is off without the marker: four sentences refuse
    return bool(m.lint(FOUR))


def w6(m):   # the 50-word sentence cap holds: 51 tokens refuse
    return bool(m.lint(SLASH51))


WITNESS = {1: w1, 2: w2, 3: w3, 4: w4, 5: w5, 6: w6}


class T6Plants(unittest.TestCase):
    def test_each_plant_reds_its_witness_and_the_real_tool_holds_it(self):
        for n in sorted(PLANTS):
            self.assertTrue(WITNESS[n](L), "real tool fails witness %d" % n)
            self.assertFalse(WITNESS[n](plant_module(n)), "plant %d did not red its witness" % n)
            print("PLANT %d: real tool holds the witness; the plant (%r -> %r) reds it" % (n, PLANTS[n][0], PLANTS[n][1]))

    def test_plant_1_leaves_g2_exit_unchanged_but_drops_its_count_hit(self):
        # disclosed: g2 is also refused by the clause rule, so the cap at 99 cannot change g2's exit code, only its sentence-count hit
        m = plant_module(1)
        self.assertTrue(m.lint(G2))
        self.assertFalse(any(re.fullmatch(r"\d+ sentences", t) for _, t, _ in m.lint(G2)))
        self.assertEqual(m.lint(FOUR), [])


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
