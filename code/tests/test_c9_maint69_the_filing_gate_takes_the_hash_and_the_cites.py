# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-planning ·
# Vocabulary is OS-architecture (a board append-gate that recomputes the sha256 and line count of a
# plan or method file a filing line names, and reads the cite resolver's SUMMARY, before it appends).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-69 — the filing gate takes the file's hash, line count and cites itself and
refuses a figure that differs.

THE BEHAVIOR. tools/board/file-event.sh, before the first fold and before the append, finds each
planning/exec/*.md or planning/method/*.md path an EVT line names, pairs it with the NEAREST
FOLLOWING 64-hex token (and the first '<n> lines' after that token), recomputes the file's
sha256 and `wc -l`, and REFUSES (exit 12) when either differs or the file does not exist. For a
checked file under planning/exec/ it reads plancites --advise's SUMMARY line and REFUSES
(exit 13) on MISSING, BEYOND-EOF or UNRESOLVED above zero. A refusal leaves the board
byte-equal. It never fills in a figure and has no skip.

EVERY CHECK RUNS THE REAL SCRIPT against a TEMP board (BOARD_LOG) and a TEMP files root
(GATE_FILES_ROOT): never the live BOARD-EVENTS.log. The figures expected here are computed in
this module with hashlib, never taken from the gate.

PLANTS (each is the real script's text with one mutation; each must turn its scenario wrong,
so the scenario can fail):
  PLANT 1  the comparison made always-equal       -> the one-digit-changed line is FILED
  PLANT 2  the figure taken as the first 64-hex in the line, not the nearest following
                                                  -> a two-file line with both figures right is REFUSED
  PLANT 3  the plancites SUMMARY not read, exit code alone
                                                  -> a plan with an UNRESOLVED cite (plancites exits 0) is FILED
  PLANT 4  the check placed after the append      -> the refusal comes, and the board is no longer byte-equal

THE READING OF (c) PINNED HERE: GIT-OBJECT and FILE-SHA256 are plancites' RESOLVED hash states
(plancites.py docstring, 'THE STATUS OF A CITE') and do not refuse; the plan text listed them
beside MISSING in design (c), which contradicts its own section 2 and A2 (vii) and would refuse
6 of the 30 newest plans (A0-census.txt). test_a_resolved_hash_cite_is_filed pins the reading;
if the owner or archi rules the literal text, that one test and one constant change.
"""
import hashlib
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
GATE = os.path.join(REPO, 'tools', 'board', 'file-event.sh')
PLANCITES = os.path.join(REPO, 'tools', 'plan', 'plancites.py')

SEED_OPEN = '# ==================== SEED BLOCK ===================='
SEED_SHUT = '# ================== END SEED BLOCK =================='
# physical line 5 is a RULED line, so a plan cite `:005` resolves and `:900` does not.
BOARD_LINES = [
    SEED_OPEN,
    'EVT | 2026-01-01 | LIVE-PROSE | AUTHORED | seat | the seed',
    'EVT | 2026-01-01 | TRUE-VOID | AUTHORED | seat | the seed',
    SEED_SHUT,
    'EVT | 2026-01-02 | LIVE-PROSE | RULED | archi | a standing ruling',
    'EVT | 2026-01-03 | LIVE-PROSE | NOTED | archi | a note',
]


def sha_and_lines(text):
    data = text.encode('utf-8')
    return hashlib.sha256(data).hexdigest(), data.count(b'\n')


def flip_one_hex_digit(h):
    return h[:10] + ('0' if h[10] != '0' else '1') + h[11:]


@unittest.skipUnless(os.path.exists(GATE), "SKIP PRIVATE-SOURCE: needs tools/board/file-event.sh (absent in the render)")
class TFilingGateTakesTheFigures(unittest.TestCase):

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = self._td.name
        self.root = os.path.join(self.tmp, 'files')
        for d in ('planning/exec', 'planning/method', 'src', 'design'):
            os.makedirs(os.path.join(self.root, d))
        self.board = os.path.join(self.tmp, 'temp-board.events')
        with open(self.board, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(BOARD_LINES) + '\n')

    def tearDown(self):
        for dp, dn, fn in os.walk(self.tmp):
            for n in dn + fn:
                try:
                    os.chmod(os.path.join(dp, n), stat.S_IRWXU)
                except OSError:
                    pass
        self._td.cleanup()

    # ---- fixtures -------------------------------------------------------------------
    def put(self, rel, text):
        p = os.path.join(self.root, rel)
        with open(p, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text)
        return rel, p

    GOOD_PLAN = '# a plan\nit cites board :005 and planning/method/other.md :1\nlast\n'
    OTHER = 'one\ntwo\nthree\n'

    def good_pair(self):
        """A plan whose every cite resolves, and a second method file. -> (rel, sha, n)."""
        self.put('planning/method/other.md', self.OTHER)
        rel, _ = self.put('planning/exec/PLAN-A.md', self.GOOD_PLAN)
        sha, n = sha_and_lines(self.GOOD_PLAN)
        return rel, sha, n

    @staticmethod
    def evt(text):
        return 'EVT | 2026-01-07 | LIVE-PROSE | NOTED | mgr | ' + text

    def board_bytes(self):
        with open(self.board, 'rb') as fh:
            return fh.read()

    def run_gate(self, line, gate=GATE, board=None, root=None):
        body = os.path.join(self.tmp, 'body.evt')
        with open(body, 'w', encoding='utf-8') as fh:
            fh.write(line + '\n')
        env = dict(os.environ, BOARD_LOG=board or self.board, GATE_FILES_ROOT=root or self.root)
        p = subprocess.run(['bash', gate, body], env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
        return p.returncode, p.stdout

    def plancites_summary(self, plan_path):
        p = subprocess.run([sys.executable, PLANCITES, '--board', self.board, '--root', self.root,
                            '--advise', plan_path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        m = re.search(r'^SUMMARY.*$', p.stdout, re.M)
        return p.returncode, (m.group(0) if m else None)

    def assertRefusedBoardEqual(self, rc, out, code, before):
        self.assertEqual(rc, code, 'expected exit %d. Output:\n%s' % (code, out))
        self.assertIn('REFUSED', out)
        self.assertEqual(self.board_bytes(), before, 'a refusal must leave the board byte-equal')

    # ---- premises -------------------------------------------------------------------
    def test_the_temp_board_folds_and_the_good_plan_resolves_every_cite(self):
        """The refusals below are the gate's, not the board's or the plan's: the temp board
        folds and the good plan's own SUMMARY has nothing unresolved."""
        rel, sha, n = self.good_pair()
        rc = subprocess.run(['python3', os.path.join(REPO, 'tools', 'board', 'board.py'),
                             '--events', self.board, '--board'], cwd=REPO,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        self.assertEqual(rc, 0)
        prc, summ = self.plancites_summary(os.path.join(self.root, rel))
        self.assertEqual(prc, 0)
        self.assertRegex(summ, r'MISSING 0 BEYOND-EOF 0 .*UNRESOLVED 0$')

    # ---- A2 (i) to (viii) -----------------------------------------------------------
    def test_i_the_right_figures_are_filed(self):
        rel, sha, n = self.good_pair()
        before = self.board_bytes()
        line = self.evt('the plan %s, whole-file sha256 %s, %d lines.' % (rel, sha, n))
        rc, out = self.run_gate(line)
        self.assertEqual(rc, 0, out)
        self.assertIn('FILED', out)
        self.assertEqual(self.board_bytes(), before + line.encode('utf-8') + b'\n')

    def test_ii_one_hex_digit_changed_is_refused_with_both_figures_and_the_board_equal(self):
        rel, sha, n = self.good_pair()
        before = self.board_bytes()
        bad = flip_one_hex_digit(sha)
        rc, out = self.run_gate(self.evt('the plan %s, whole-file sha256 %s, %d lines.' % (rel, bad, n)))
        self.assertRefusedBoardEqual(rc, out, 12, before)
        self.assertIn(bad, out, 'the stated figure is printed')
        self.assertIn(sha, out, 'the real figure is printed')

    def test_iii_the_right_hash_and_a_wrong_line_count_is_refused(self):
        rel, sha, n = self.good_pair()
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('the plan %s, whole-file sha256 %s, %d lines.' % (rel, sha, n + 1)))
        self.assertRefusedBoardEqual(rc, out, 12, before)
        self.assertIn('stated %d, real %d' % (n + 1, n), out)

    def test_iv_a_path_with_no_figure_is_a_cite_only_and_so_is_an_eight_hex_prefix(self):
        rel, sha, n = self.good_pair()
        rc, out = self.run_gate(self.evt('see %s and %s for the rest.' % (rel, 'planning/exec/NOT-THERE.md')))
        self.assertEqual(rc, 0, 'a bare path (even an absent one) is not checked. ' + out)
        rc, out = self.run_gate(self.evt('the plan %s at its prefix %s (%d lines)' % (rel, flip_one_hex_digit(sha)[:8], n + 5)))
        self.assertEqual(rc, 0, 'an 8-hex prefix is not a figure: not checked. ' + out)

    def test_v_a_figure_stated_for_a_file_that_does_not_exist_is_refused(self):
        self.good_pair()
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('planning/exec/ABSENT.md, whole-file sha256 %s, 3 lines' % ('a' * 64)))
        self.assertRefusedBoardEqual(rc, out, 12, before)
        self.assertIn('NO SUCH FILE', out)

    def test_vi_a_two_file_line_checks_each_figure_against_its_own_bytes(self):
        rel, sha, n = self.good_pair()
        osha, on = sha_and_lines(self.OTHER)
        orel = 'planning/method/other.md'
        both_right = 'A %s, sha256 %s, %d lines; B %s, sha256 %s, %d lines.' % (rel, sha, n, orel, osha, on)
        rc, out = self.run_gate(self.evt(both_right))
        self.assertEqual(rc, 0, 'each file against its own figure -> filed. ' + out)
        before = self.board_bytes()
        # A wrong, B right: only A is named.
        rc, out = self.run_gate(self.evt('A %s, sha256 %s, %d lines; B %s, sha256 %s, %d lines.' % (rel, flip_one_hex_digit(sha), n, orel, osha, on)))
        self.assertRefusedBoardEqual(rc, out, 12, before)
        self.assertIn(rel, out)
        self.assertNotIn('  ' + orel + '\n', out, 'the right file must not be named as wrong')
        # A right, B wrong: only B is named.
        rc, out = self.run_gate(self.evt('A %s, sha256 %s, %d lines; B %s, sha256 %s, %d lines.' % (rel, sha, n, orel, osha, on + 2)))
        self.assertRefusedBoardEqual(rc, out, 12, before)
        self.assertIn('  ' + orel + '\n', out)
        self.assertNotIn('  ' + rel + '\n', out)

    def test_vii_a_plan_whose_cite_does_not_resolve_is_refused_and_the_all_resolving_plan_is_filed(self):
        cases = {
            'MISSING': '# p\nboard :900 does not exist\n',
            'BEYOND-EOF': '# p\nfile planning/method/other.md :99 is beyond the end\n',
            'UNRESOLVED': '# p\nthe hash d34db33f names nothing\n',
        }
        self.put('planning/method/other.md', self.OTHER)
        for kind, text in cases.items():
            rel, p = self.put('planning/exec/PLAN-%s.md' % kind.replace('-', ''), text)
            sha, n = sha_and_lines(text)
            with self.subTest(kind=kind):
                if kind == 'UNRESOLVED':
                    prc, summ = self.plancites_summary(p)
                    self.assertEqual(prc, 0, 'premise: plancites exits 0 on an UNRESOLVED hash cite')
                    self.assertIn('UNRESOLVED 1', summ)
                before = self.board_bytes()
                rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)))
                self.assertRefusedBoardEqual(rc, out, 13, before)
                self.assertIn('SUMMARY', out)
                self.assertRegex(out, r'%s [1-9]' % re.escape(kind))
        rel, sha, n = self.good_pair()
        rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)))
        self.assertEqual(rc, 0, out)

    def test_a_resolved_hash_cite_is_filed(self):
        """GIT-OBJECT / FILE-SHA256 are plancites' RESOLVED hash states; the gate reads them as
        resolved (see the module docstring for the plan-text conflict this pins)."""
        osha, _ = sha_and_lines(self.OTHER)
        self.put('planning/method/other.md', self.OTHER)
        text = '# p\nthe named planning/method/other.md has sha256 prefix %s\n' % osha[:8]
        rel, p = self.put('planning/exec/PLAN-H.md', text)
        prc, summ = self.plancites_summary(p)
        self.assertIn('FILE-SHA256 1', summ, 'premise: the cite resolves as a file sha256: ' + str(summ))
        sha, n = sha_and_lines(text)
        rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)))
        self.assertEqual(rc, 0, out)

    def test_viii_a_path_outside_the_two_folders_is_not_checked(self):
        self.good_pair()
        junk = 'f' * 64
        for p in ('src/module.md', 'design/76-paper.md', 'src/awigos/x.py', 'planning/exec/../../src/x.md'):
            rc, out = self.run_gate(self.evt('the file %s, sha256 %s, 9 lines' % (p, junk)))
            self.assertEqual(rc, 0, '%s must not be checked. %s' % (p, out))

    # ---- the pairing rule's edges ---------------------------------------------------
    def test_the_count_may_carry_a_thousands_comma_and_a_count_before_the_hash_is_not_read(self):
        text = ''.join('l%d\n' % i for i in range(1948))
        self.put('planning/method/big.md', text)
        sha, n = sha_and_lines(text)
        rc, out = self.run_gate(self.evt('planning/method/big.md, sha256 %s, 1,948 lines' % sha))
        self.assertEqual(rc, 0, out)
        rc, out = self.run_gate(self.evt('3 lines planning/method/big.md, sha256 %s' % sha))
        self.assertEqual(rc, 0, 'a count before the hash is not a figure of the path. ' + out)

    def test_an_absolute_path_is_found_and_checked_against_the_root(self):
        rel, sha, n = self.good_pair()
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('<HOME>/apps/' + 'gov' + '-' + 'os' + '/%s, sha256 %s, %d lines' % (rel, flip_one_hex_digit(sha), n)))
        self.assertRefusedBoardEqual(rc, out, 12, before)

    def test_two_different_hex_tokens_after_a_path_take_the_first(self):
        rel, sha, n = self.good_pair()
        rc, out = self.run_gate(self.evt('%s sha256 %s, %d lines; the disk hashes %s' % (rel, sha, n, 'b' * 64)))
        self.assertEqual(rc, 0, 'the nearest following figure is the stated one. ' + out)

    # ---- fail closed ----------------------------------------------------------------
    def test_a_plan_whose_board_cannot_be_read_is_refused_for_want_of_a_summary(self):
        rel, sha, n = self.good_pair()
        gone = os.path.join(self.tmp, 'no-such-board.events')
        rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)), board=gone)
        self.assertEqual(rc, 13, out)
        self.assertIn('no SUMMARY', out)

    def test_a_file_that_cannot_be_read_refuses_with_exit_14_and_the_board_equal(self):
        rel, sha, n = self.good_pair()
        os.chmod(os.path.join(self.root, rel), 0)
        if os.access(os.path.join(self.root, rel), os.R_OK):
            self.skipTest('running with read access to a mode-0 file (privileged user)')
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)))
        self.assertRefusedBoardEqual(rc, out, 14, before)

    def test_the_existing_refusals_still_fire(self):
        """Not widened, not reordered: an EVT line with no figure still meets the old gate."""
        self.good_pair()
        before = self.board_bytes()
        rc, out = self.run_gate('EVT | 2026-01-07 | LIVE-PROSE | DISPATCHED | mgr | no authority named')
        self.assertEqual(rc, 4, out)
        self.assertEqual(self.board_bytes(), before)

    # ---- PLANTS ---------------------------------------------------------------------
    def plant_script(self, name, edits):
        """Write a mutated copy of the REAL gate; every anchor must exist exactly once."""
        text = open(GATE, encoding='utf-8').read()
        for old, new in edits:
            self.assertEqual(text.count(old), 1, 'plant %s: anchor not found exactly once: %r' % (name, old))
            text = text.replace(old, new)
        path = os.path.join(self.tmp, 'plant-%s.sh' % name)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(text)
        return path

    def test_plant1_an_always_equal_comparison_lets_the_wrong_line_in(self):
        gate = self.plant_script('1', [(
            "differs = (real_sha != stated) or (stated_n is not None and stated_n != real_n)",
            "differs = False")])
        rel, sha, n = self.good_pair()
        rc, out = self.run_gate(self.evt('the plan %s, whole-file sha256 %s, %d lines.' % (rel, flip_one_hex_digit(sha), n)), gate=gate)
        self.assertEqual(rc, 0, 'PLANT 1 must let the wrong line in, or (ii) cannot fail. ' + out)
        self.assertIn('FILED', out)

    def test_plant2_the_first_hex_in_the_line_mispairs_a_two_file_line(self):
        gate = self.plant_script('2', [(
            "seg = line[m.end():bound]", "seg = line[:bound]")])
        rel, sha, n = self.good_pair()
        osha, on = sha_and_lines(self.OTHER)
        rc, out = self.run_gate(self.evt('A %s, sha256 %s, %d lines; B planning/method/other.md, sha256 %s, %d lines.' % (rel, sha, n, osha, on)), gate=gate)
        self.assertEqual(rc, 12, 'PLANT 2 must refuse a line whose two figures are both right, or (vi) cannot fail. ' + out)

    def test_plant3_the_exit_code_alone_files_an_unresolved_cite(self):
        gate = self.plant_script('3', [(
            "refuse = [k for k in REFUSE if counts.get(k, 0) > 0]",
            "refuse = ['EXIT'] if cp.returncode else []")])
        self.put('planning/method/other.md', self.OTHER)
        text = '# p\nthe hash d34db33f names nothing\n'
        rel, p = self.put('planning/exec/PLAN-U.md', text)
        prc, summ = self.plancites_summary(p)
        self.assertEqual(prc, 0)
        self.assertIn('UNRESOLVED 1', summ)
        sha, n = sha_and_lines(text)
        rc, out = self.run_gate(self.evt('plan %s, sha256 %s, %d lines.' % (rel, sha, n)), gate=gate)
        self.assertEqual(rc, 0, 'PLANT 3 must file the UNRESOLVED plan, or (vii) cannot fail. ' + out)

    def test_plant4_a_check_after_the_append_refuses_but_the_board_has_moved(self):
        call = 'filing_gate_figures "$BODY" || exit $?\n'
        gate = self.plant_script('4', [
            (call, ''),
            ('cat "$BODY" >> "$LOG"\n', 'cat "$BODY" >> "$LOG"\n' + call)])
        rel, sha, n = self.good_pair()
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('the plan %s, whole-file sha256 %s, %d lines.' % (rel, flip_one_hex_digit(sha), n)), gate=gate)
        self.assertEqual(rc, 12, out)
        self.assertNotEqual(self.board_bytes(), before,
                            'PLANT 4: a check after the append leaves the refused line on the board, so (ii)\'s byte-equal assertion can fail')


if __name__ == '__main__':
    unittest.main()
