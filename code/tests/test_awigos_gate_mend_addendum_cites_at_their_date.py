# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture
# vocabulary (tests of the filing gate's cite check: a cite in an earlier addendum of a pre-flight
# file is judged at the commit that wrote its line). NON-GOAL: no offensive capability.
# Full declaration: SCOPE-STATEMENT.md.
"""THE FILING GATE'S MEND: A CITE IN AN EARLIER ADDENDUM IS JUDGED AT THE DATE IT WAS WRITTEN (board :13675).

THE FAULT. A pre-flight file (a plan under planning/exec/preflight/) holds addenda, and every file-line cite
in them was checked against TODAY's copy of the cited file. A cite that was right on its own day turned
BEYOND-EOF when the cited file later shrank, and the filing gate (MAINT-69, check (c)) refused every line
that named that pre-flight file.

THE RULE UNDER TEST (tools/plan/plancites.py, the mend):
  1. An addendum is a heading `## ADDENDUM ...` of one to six '#'; its section runs to the next heading.
  2. A FILE cite in an EARLIER addendum of a plan under planning/exec/preflight/ is judged against the
     cited file as it stood at THE COMMIT THAT ADDED ITS LINE (git blame of that line, then that commit's copy).
  3. A cite in the NEWEST addendum, or outside any addendum, is judged against today's file, as before.
  4. A cite the mend cannot judge at its date is UNRESOLVED, and the gate refuses it. The mend never falls
     back to today's file for it, so it never passes a cite that was wrong on its own day.

THE SCENARIOS (each one a scratch git history, never the tree):
  S1  an earlier cite passes after its file shrinks          S5  a renamed plan keeps each line's date
  S2  the newest addendum's cite past the end is refused     S6  a line not committed yet is refused
  S3  a cite wrong on its own day is refused though today's   S7  a cite to a file its commit did not hold is refused
      file has the line                                       S8  a plan outside the folder is judged as before
  S4  a line rewritten later is judged at its rewrite date

THE GATE: the real tools/board/file-event.sh as a scratch copy whose R is aimed at this repository (the one
edit), run against a temp board (BOARD_LOG) and a scratch repository (GATE_FILES_ROOT). Never the live board.
THE PLANTS: the tool with the mend switched off, and the tool with the at-date judgement replaced: the
scenarios that must turn red do turn red, so each check is known to be able to fail.
Binding read of this module in tests/suite_classes.py: the tool's path, tools/plan/plancites.py.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
PLANCITES = os.path.join(REPO, 'tools', 'plan', 'plancites.py')
GATE = os.path.join(REPO, 'tools', 'board', 'file-event.sh')
PREFLIGHT = 'planning/exec/preflight/'
PLAN = PREFLIGHT + 'SCRATCH-PLAN.md'
PLAN_B = PREFLIGHT + 'SCRATCH-PLAN-B.md'
PLAN_OUT = 'planning/exec/SCRATCH-PLAN.md'
CITED = 'planning/method/cited.txt'
LATER = 'planning/method/later.txt'
BOARD_SEED = [
    '# ==================== SEED BLOCK ====================',
    'EVT | 2026-01-01 | LIVE-PROSE | AUTHORED | seat | the seed',
    'EVT | 2026-01-01 | TRUE-VOID | AUTHORED | seat | the seed',
    '# ================== END SEED BLOCK ==================',
    'EVT | 2026-01-02 | LIVE-PROSE | RULED | archi | a standing ruling',
    'EVT | 2026-01-03 | LIVE-PROSE | NOTED | archi | a note',
]


def git(cwd, *args):
    p = subprocess.run(['git', '-C', cwd] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError('git %s failed: %s' % (' '.join(args), p.stderr.strip()))
    return p.stdout.strip()


def rows(n):
    return ''.join('row %d\n' % i for i in range(1, n + 1))


def plan_text(*addenda):
    """a plan: a title line, then each addendum as its heading and its one premise line"""
    out = ['# scratch pre-flight\n']
    for heading, premise in addenda:
        out.append('%s\n%s\n' % (heading, premise))
    return ''.join(out)


def cite(path, n):
    return 'premise: %s:%d' % (path, n)


def check(tool, s, plan_rel, board=None):
    """the tool run as the gate runs it (--board, --root, --advise, the plan's path): -> (rc, output lines)"""
    env = dict(os.environ, PLANCITES_HISTORY_CACHE='off')
    p = subprocess.run([sys.executable, '-B', tool, '--board', board or s.board, '--root', s.root,
                        '--advise', os.path.join(s.root, plan_rel)],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    return p.returncode, p.stdout.splitlines()


def line_of(out, n):
    """the output line of the one cite on plan line n (a marker when there is none)"""
    hits = [x for x in out if x.startswith('%d FILE ' % n)]
    return hits[0] if len(hits) == 1 else '(no single cite on plan line %d)' % n


def summary(out):
    hits = [x for x in out if x.startswith('SUMMARY ')]
    return hits[0] if hits else '(no SUMMARY line)'


def mutate(path, edits):
    """a copy of the text of a file with each (old, new) edit made once; every anchor must stand exactly once"""
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    for old, new in edits:
        if text.count(old) != 1:
            raise AssertionError('anchor does not stand exactly once: %r' % old)
        text = text.replace(old, new)
    return text


class Scratch(object):
    """a scratch git repository with its own history, and a temp board for the gate; never the tree"""

    def __init__(self):
        self.dir = tempfile.mkdtemp(prefix='gatemend-')
        self.root = os.path.join(self.dir, 'files')
        os.makedirs(self.root)
        git(self.root, 'init', '-q')
        self.board = os.path.join(self.dir, 'board.events')
        with open(self.board, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(BOARD_SEED) + '\n')

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)

    def commit(self, message):
        git(self.root, 'add', '-A')
        git(self.root, '-c', 'commit.gpgsign=false', '-c', 'user.name=builder', '-c', 'user.email=builder@invalid',
            'commit', '-q', '-m', message)
        return git(self.root, 'rev-parse', 'HEAD')

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding='utf-8') as fh:
            return fh.read()

    def read_bytes(self, rel):
        with open(os.path.join(self.root, rel), 'rb') as fh:
            return fh.read()

    def close(self):
        for dp, dn, fn in os.walk(self.dir):
            for n in dn + fn:
                try:
                    os.chmod(os.path.join(dp, n), stat.S_IRWXU)
                except OSError:
                    pass
        shutil.rmtree(self.dir, ignore_errors=True)


def two_addenda(s, first, newest, plan=PLAN):
    """a plan with two addenda, each one premise cite of the cited file: first (line 3) and newest (line 5)"""
    s.write(plan, plan_text(('## ADDENDUM A1, scratch, first', cite(CITED, first)),
                            ('## ADDENDUM A2, scratch, second', cite(CITED, newest))))


class TestStatic(unittest.TestCase):
    def test_the_tool_keeps_its_statuses_and_names_the_pre_flight_folder(self):
        spec = importlib.util.spec_from_file_location('plancites_under_test', PLANCITES)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        # the SUMMARY line keeps its form: the mend adds no status, it adds a reason to UNRESOLVED
        self.assertEqual(mod.STATUSES, ('RESOLVES', 'MISSING', 'BEYOND-EOF', 'GIT-OBJECT', 'FILE-SHA256', 'UNRESOLVED'))
        self.assertEqual(mod.PREFLIGHT_DIR, PREFLIGHT)

    def test_the_gate_refuses_an_unresolved_cite(self):
        # the gate's own refusal list names UNRESOLVED (file-event.sh is not edited by the mend)
        with open(GATE, encoding='utf-8') as fh:
            self.assertIn("REFUSE = ('MISSING', 'BEYOND-EOF', 'UNRESOLVED')", fh.read())


class TestAtItsDate(unittest.TestCase):
    def setUp(self):
        self.s = Scratch()

    def tearDown(self):
        self.s.close()

    def test_s1_an_earlier_cite_is_judged_at_its_date_and_passes_after_the_file_shrinks(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 10, 3)
        day1 = s.commit('day one: the ten-line file and the two addenda')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks to five lines')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 0, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:10 -> RESOLVES at %s: row 10' % (CITED, day1[:9]))
        self.assertEqual(line_of(out, 5), '5 FILE %s:3 -> RESOLVES row 3' % CITED)
        self.assertIn('BEYOND-EOF 0', summary(out))
        self.assertIn('UNRESOLVED 0', summary(out))

    def test_s2_the_newest_addendums_cite_past_the_end_of_todays_file_is_refused(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 3, 10)
        day1 = s.commit('day one')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 5), '5 FILE %s:10 -> BEYOND-EOF file has 5 lines' % CITED)
        self.assertEqual(line_of(out, 3), '3 FILE %s:3 -> RESOLVES at %s: row 3' % (CITED, day1[:9]))

    def test_s3_an_earlier_cite_wrong_on_its_own_day_is_refused_though_todays_file_has_the_line(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 50, 3)
        day1 = s.commit('day one: a cite to line 50 of a ten-line file')
        s.write(CITED, rows(60))
        s.commit('day two: the file grows to sixty lines')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:50 -> BEYOND-EOF at %s: file has 10 lines' % (CITED, day1[:9]))
        # the control: the same line cited from a NEWEST addendum is judged against today's file and passes
        s.write(PLAN, plan_text(('## ADDENDUM A1, scratch, first', cite(CITED, 50)),
                                ('## ADDENDUM A2, scratch, second', cite(CITED, 3)),
                                ('## ADDENDUM A3, scratch, third', cite(CITED, 50))))
        s.commit('day three: a newest addendum cites line 50 of today\'s file')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:50 -> BEYOND-EOF at %s: file has 10 lines' % (CITED, day1[:9]))
        self.assertEqual(line_of(out, 7), '7 FILE %s:50 -> RESOLVES row 50' % CITED)

    def test_s4_a_cite_line_rewritten_later_is_judged_at_the_day_it_was_rewritten(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 8, 3)
        s.commit('day one: a cite to line 8')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks to five lines')
        s.write(PLAN, plan_text(('## ADDENDUM A1, scratch, first', 'premise (restated): %s:8' % CITED),
                                ('## ADDENDUM A2, scratch, second', cite(CITED, 3))))
        day3 = s.commit('day three: the first addendum is restated with the same cite')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:8 -> BEYOND-EOF at %s: file has 5 lines' % (CITED, day3[:9]))

    def test_s5_a_renamed_plan_keeps_the_date_of_each_line(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 10, 3)
        day1 = s.commit('day one')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks')
        git(s.root, 'mv', PLAN, PLAN_B)
        s.commit('day three: the plan is renamed within the pre-flight folder')
        rc, out = check(PLANCITES, s, PLAN_B)
        self.assertEqual(rc, 0, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:10 -> RESOLVES at %s: row 10' % (CITED, day1[:9]))

    def test_s6_a_line_of_an_earlier_addendum_not_committed_yet_is_refused(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 3, 3)
        day1 = s.commit('day one')
        lines = s.read(PLAN).split('\n')
        lines.insert(3, cite(CITED, 2) + ' (not committed)')          # becomes plan line 4, in the first addendum
        s.write(PLAN, '\n'.join(lines))
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 4), '4 FILE %s:2 -> UNRESOLVED mend: line 4 is not committed yet' % CITED)
        self.assertEqual(line_of(out, 3), '3 FILE %s:3 -> RESOLVES at %s: row 3' % (CITED, day1[:9]))

    def test_s7_a_cite_to_a_file_its_commit_did_not_hold_is_refused(self):
        s = self.s
        s.write(CITED, rows(10))
        s.write(PLAN, plan_text(('## ADDENDUM A1, scratch, first', cite(LATER, 1)),
                                ('## ADDENDUM A2, scratch, second', cite(CITED, 3))))
        day1 = s.commit('day one: a cite to a file not yet written')
        s.write(LATER, rows(3))
        s.commit('day two: the file is written')
        rc, out = check(PLANCITES, s, PLAN)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:1 -> UNRESOLVED mend: no file %s at %s' % (LATER, LATER, day1[:9]))

    def test_s8_a_plan_outside_the_pre_flight_folder_is_judged_today_as_before(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 10, 3, plan=PLAN_OUT)
        s.commit('day one')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks')
        rc, out = check(PLANCITES, s, PLAN_OUT)
        self.assertEqual(rc, 1, out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:10 -> BEYOND-EOF file has 5 lines' % CITED)


class TestGate(unittest.TestCase):
    """the real filing gate, as a scratch copy aimed at a scratch repository; the one edit is its R line"""

    def setUp(self):
        self.s = Scratch()
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 10, 3)
        s.commit('day one')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks')

    def tearDown(self):
        self.s.close()

    def board_bytes(self):
        with open(self.s.board, 'rb') as fh:
            return fh.read()

    def gate_copy(self, tree_root, name):
        with open(GATE, encoding='utf-8') as fh:
            text = fh.read()
        new, n = re.subn(r'(?m)^R=\S+$', 'R="%s"' % tree_root, text, count=1)
        self.assertEqual(n, 1, 'the gate has one R line')
        path = os.path.join(self.s.dir, name + '.sh')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(new)
        return path

    def body(self):
        raw = self.s.read_bytes(PLAN)
        return ('EVT | 2026-12-13 | LIVE-PROSE | NOTED | mgr | the scratch pre-flight %s sha256 %s %d lines'
                % (PLAN, hashlib.sha256(raw).hexdigest(), raw.count(b'\n')))

    def run_gate(self, gate):
        body = os.path.join(self.s.dir, 'body.evt')
        with open(body, 'w', encoding='utf-8') as fh:
            fh.write(self.body() + '\n')
        env = dict(os.environ, BOARD_LOG=self.s.board, GATE_FILES_ROOT=self.s.root)
        p = subprocess.run(['bash', gate, body], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, env=env)
        return p.returncode, p.stdout

    def test_g1_the_real_gate_files_the_plan_whose_earlier_cite_is_judged_at_its_date(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.gate_copy(REPO, 'gate-real'))
        self.assertEqual(rc, 0, out)
        after = self.board_bytes()
        self.assertNotEqual(after, before)
        self.assertTrue(after.decode('utf-8').rstrip('\n').endswith(self.body()))

    def test_g2_plant_the_same_gate_refuses_the_same_plan_when_the_mend_is_switched_off(self):
        tree = os.path.join(self.s.dir, 'mutant-tree')
        os.makedirs(os.path.join(tree, 'tools', 'plan'))
        with open(os.path.join(tree, 'tools', 'plan', 'plancites.py'), 'w', encoding='utf-8') as fh:
            fh.write(mutate(PLANCITES, [('PREFLIGHT_DIR = "planning/exec/preflight/"',
                                         'PREFLIGHT_DIR = "planning/exec/none/"')]))
        before = self.board_bytes()
        rc, out = self.run_gate(self.gate_copy(tree, 'gate-mutant'))
        self.assertEqual(rc, 13, out)
        self.assertIn('REFUSED', out)
        self.assertEqual(self.board_bytes(), before, 'a refusal leaves the board byte-equal')

    def test_g3_the_real_gate_refuses_a_newest_addendum_cite_past_the_end_of_todays_file(self):
        s = self.s
        two_addenda(s, 3, 10)          # the first addendum's cite is judged at its date; the newest cites line 10 of a five-line file
        s.commit('day three: the newest addendum cites line 10')
        before = self.board_bytes()
        rc, out = self.run_gate(self.gate_copy(REPO, 'gate-real-refuse'))
        self.assertEqual(rc, 13, out)
        self.assertIn('REFUSED: FILING GATE (MAINT-69)', out)
        self.assertIn('-> BEYOND-EOF file has 5 lines', out)
        self.assertEqual(self.board_bytes(), before, 'a refusal leaves the board byte-equal')


class TestChecksCanFail(unittest.TestCase):
    """two mutated copies of the tool: each must turn its scenario red"""

    def setUp(self):
        self.s = Scratch()

    def tearDown(self):
        self.s.close()

    def mutant(self, name, edits):
        path = os.path.join(self.s.dir, name + '-plancites.py')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(mutate(PLANCITES, edits))
        return path

    def test_plant_m1_with_the_mend_switched_off_the_earlier_cite_is_refused(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 10, 3)
        s.commit('day one')
        s.write(CITED, rows(5))
        s.commit('day two: the file shrinks')
        tool = self.mutant('m1', [('PREFLIGHT_DIR = "planning/exec/preflight/"', 'PREFLIGHT_DIR = "planning/exec/none/"')])
        rc, out = check(tool, s, PLAN)
        self.assertEqual(rc, 1, 'the plant must turn S1 red (the earlier cite refused): %s' % out)
        self.assertEqual(line_of(out, 3), '3 FILE %s:10 -> BEYOND-EOF file has 5 lines' % CITED)

    def test_plant_m2_with_the_at_date_judgement_replaced_the_wrong_cite_passes(self):
        s = self.s
        s.write(CITED, rows(10))
        two_addenda(s, 50, 3)
        day1 = s.commit('day one: a cite to line 50 of a ten-line file')
        s.write(CITED, rows(60))
        s.commit('day two: the file grows to sixty lines')
        tool = self.mutant('m2', [('st, what = judge_lines(lines, n, m)', 'st, what = "RESOLVES", "replaced"')])
        rc, out = check(tool, s, PLAN)
        self.assertNotEqual(rc, 1, 'the plant must turn S3 red (the wrong-on-its-day cite passes): %s' % out)
        self.assertIn('3 FILE %s:50 -> RESOLVES at %s: replaced' % (CITED, day1[:9]), out)


if __name__ == '__main__':
    unittest.main()
