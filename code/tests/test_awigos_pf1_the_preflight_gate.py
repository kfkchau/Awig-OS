# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-planning ·
# Vocabulary is OS-architecture (a board append-gate that refuses an AUTHORED plan line on an
# AWIG unit unless the line names the unit's pre-flight file and a 64-hex sha256).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-PF1 — THE PRE-FLIGHT GATE: tools/board/file-event.sh refuses an AUTHORED line on an
AWIG-* unit that names no `planning/exec/preflight/<unit>-PREFLIGHT.md` (its OWN unit field)
followed by a 64-hex token. The token is checked by the EXISTING MAINT-69 figure check (exit 12);
the new check demands the name only (exit 15, text 'REFUSED: PRE-FLIGHT GATE (PF1)'). Every
other line files as before.

Why it exists: the owner, 8 Nov 2026: 'How can we max carve into your shit brain so that you do
that all the time? Apparently you drop it as compacting'; mtr's standing rule, board :9755.

EVERY CHECK RUNS THE REAL SCRIPT over a TEMP board (the BOARD_LOG override) and a TEMP files root
(GATE_FILES_ROOT). The live BOARD-EVENTS.log is never written: class setup and teardown hash its
first-N-bytes prefix (N = its size at class setup) and the two must be equal.

PLANTS (the real script's text with one mutation, each asserted to apply exactly once; each must
turn its scenario wrong, so the scenario can fail):
  PLANT 1  the call of the check removed               -> a nameless AUTHORED AWIG line is FILED
  PLANT 2  the unit field ignored (any unit's
           pre-flight file accepted)                   -> a line naming ANOTHER unit's file is FILED
  PLANT 3  the 64-hex token not demanded               -> a path with no hash is FILED
  PLANT 4  the AWIG- prefix test dropped               -> an AUTHORED line on a non-AWIG unit is REFUSED
  PLANT 5  the AUTHORED verb test dropped              -> a NOTED line on an AWIG unit is REFUSED
"""
import hashlib
import os
import secrets
import stat
import subprocess
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
LIVE_GATE = os.path.join(REPO, 'tools', 'board', 'file-event.sh')
# PF1_GATE: a builder points the module at a scratch copy of the script before the one
# atomic replacement; unset, the script that ships is the script under test.
GATE = os.environ.get('PF1_GATE') or LIVE_GATE
LIVE_BOARD = os.path.join(REPO, 'planning', 'build', 'BOARD-EVENTS.log')

SEED_OPEN = '# ==================== SEED BLOCK ===================='
SEED_SHUT = '# ================== END SEED BLOCK =================='
BOARD_LINES = [
    SEED_OPEN,
    'EVT | 2026-01-01 | LIVE-PROSE | AUTHORED | seat | the seed',
    'EVT | 2026-01-01 | TRUE-VOID | AUTHORED | seat | the seed',
    SEED_SHUT,
    'EVT | 2026-01-02 | LIVE-PROSE | RULED | archi | a standing ruling',
    'EVT | 2026-01-03 | LIVE-PROSE | NOTED | archi | a note',
]

# ONE TOKEN, FIXED PER RUN (mgr's amend of A2 (iv), board :9763). Every line this module files
# carries it, so a search of the LIVE board for it after the run must print nothing: that
# search catches a test that MISSED the BOARD_LOG override and appended to the live record,
# which the first-N-lines hash cannot (the live board also grows by other seats' lines).
# The run's driver may draw the token and pass it in PF1_TOKEN; unset, it is drawn here, once.
TOKEN = os.environ.get('PF1_TOKEN') or ('PF1TOKEN-' + secrets.token_hex(8))

UNIT = 'AWIG-DEMO'
OTHER_UNIT = 'AWIG-OTHER'
PREFLIGHT_TEXT = '# the pre-flight\nQ1 answered at file:1\nlast\n'
OTHER_TEXT = '# another unit pre-flight\nQ1 answered elsewhere\nlast\n'


def sha_of(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def prefix_sha(path, n):
    with open(path, 'rb') as fh:
        return hashlib.sha256(fh.read(n)).hexdigest()


def pf_path(unit):
    return 'planning/exec/preflight/%s-PREFLIGHT.md' % unit


@unittest.skipUnless(os.path.exists(LIVE_GATE), "SKIP PRIVATE-SOURCE: needs tools/board/file-event.sh (absent in the render)")
class TPreflightGate(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.live_n = os.path.getsize(LIVE_BOARD) if os.path.exists(LIVE_BOARD) else 0
        cls.live_sha = prefix_sha(LIVE_BOARD, cls.live_n) if cls.live_n else None

    @classmethod
    def tearDownClass(cls):
        if cls.live_n:
            assert prefix_sha(LIVE_BOARD, cls.live_n) == cls.live_sha, 'the live board prefix moved during this module'
        if os.path.exists(LIVE_BOARD):
            with open(LIVE_BOARD, 'rb') as fh:
                assert TOKEN.encode('utf-8') not in fh.read(), 'a line carrying this run token reached the LIVE board'

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = self._td.name
        self.root = os.path.join(self.tmp, 'files')
        os.makedirs(os.path.join(self.root, 'planning', 'exec', 'preflight'))
        os.makedirs(os.path.join(self.root, 'planning', 'method'))
        self.board = os.path.join(self.tmp, 'temp-board.events')
        with open(self.board, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(BOARD_LINES) + '\n')
        self.put(pf_path(UNIT), PREFLIGHT_TEXT)
        self.put(pf_path(OTHER_UNIT), OTHER_TEXT)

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
        return p

    @staticmethod
    def evt(unit, verb, text):
        return 'EVT | 2026-01-07 | %s | %s | mtr | %s %s' % (unit, verb, text, TOKEN)

    def board_bytes(self):
        with open(self.board, 'rb') as fh:
            return fh.read()

    def run_gate(self, line, gate=None, board=None):
        body = os.path.join(self.tmp, 'body.evt')
        with open(body, 'w', encoding='utf-8') as fh:
            fh.write(line + '\n')
        env = dict(os.environ, BOARD_LOG=board or self.board, GATE_FILES_ROOT=self.root)
        p = subprocess.run(['bash', gate or GATE, body], env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
        return p.returncode, p.stdout

    def plant(self, name, old, new):
        """A copy of the script under test with ONE mutation, which must apply exactly once."""
        with open(GATE, encoding='utf-8') as fh:
            text = fh.read()
        self.assertEqual(text.count(old), 1, 'PLANT %s: the mutated text must occur exactly once' % name)
        p = os.path.join(self.tmp, 'file-event-plant-%s.sh' % name)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(text.replace(old, new))
        return p

    def good_line(self, unit=UNIT):
        return self.evt(unit, 'AUTHORED', 'the plan, pre-flight %s sha256 %s answers read.' % (
            pf_path(unit), sha_of(PREFLIGHT_TEXT if unit == UNIT else OTHER_TEXT)))

    def assertRefusedPF1(self, rc, out, before):
        self.assertEqual(rc, 15, 'expected exit 15. Output:\n%s' % out)
        self.assertIn('REFUSED: PRE-FLIGHT GATE (PF1): an AUTHORED plan line names no pre-flight file for %s' % UNIT, out)
        self.assertEqual(self.board_bytes(), before, 'a refusal must leave the board byte-equal')

    # ---- premises -------------------------------------------------------------------
    def test_the_temp_board_folds_and_the_good_line_files(self):
        """The refusals below are the PF1 check's, not the board's: the temp board folds
        and the good line (name + right hash) is FILED."""
        rc = subprocess.run(['python3', os.path.join(REPO, 'tools', 'board', 'board.py'),
                             '--events', self.board, '--board'], cwd=REPO,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        self.assertEqual(rc, 0)
        before = self.board_bytes()
        line = self.good_line()
        rc, out = self.run_gate(line)
        self.assertEqual(rc, 0, out)
        self.assertIn('FILED', out)
        self.assertEqual(self.board_bytes(), before + line.encode('utf-8') + b'\n')

    def test_the_gate_under_test_never_points_at_the_live_board(self):
        self.assertNotEqual(os.path.abspath(self.board), os.path.abspath(LIVE_BOARD))
        self.assertTrue(self.board.startswith(self.tmp))

    def test_every_filed_line_carries_the_run_token(self):
        line = self.good_line()
        self.assertTrue(line.endswith(TOKEN))
        self.assertTrue(self.evt(UNIT, 'NOTED', 'x').endswith(TOKEN))
        rc, out = self.run_gate(line)
        self.assertEqual(rc, 0, out)
        self.assertIn(TOKEN.encode('utf-8'), self.board_bytes())

    # ---- A2 (i) the refusal ---------------------------------------------------------
    def test_i_a_nameless_authored_awig_line_is_refused_and_the_log_is_byte_equal(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'the plan, no premise answers named.'))
        self.assertRefusedPF1(rc, out, before)
        self.assertIn(pf_path(UNIT), out, 'the refusal names the file the line must hold')

    def test_i_a_path_with_no_hash_is_refused(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'the plan, pre-flight %s read.' % pf_path(UNIT)))
        self.assertRefusedPF1(rc, out, before)

    def test_i_a_hash_prefix_is_not_a_hash(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'pre-flight %s sha256 %s.' % (pf_path(UNIT), sha_of(PREFLIGHT_TEXT)[:16])))
        self.assertRefusedPF1(rc, out, before)

    def test_i_a_hash_with_no_path_is_refused(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'the plan, sha256 %s.' % sha_of(PREFLIGHT_TEXT)))
        self.assertRefusedPF1(rc, out, before)

    def test_i_the_hash_before_the_path_does_not_count(self):
        """The figure check pairs a path with the hash that FOLLOWS it; so does this check."""
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'sha256 %s then pre-flight %s.' % (sha_of(PREFLIGHT_TEXT), pf_path(UNIT))))
        self.assertRefusedPF1(rc, out, before)

    def test_i_a_verb_with_a_suffix_is_still_authored(self):
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED(re-cut)', 'the plan, no premise answers named.'))
        self.assertRefusedPF1(rc, out, before)

    def test_i_the_refusal_comes_before_the_fold_and_the_lock(self):
        """A board that does not fold, and a board that is absent, still give PF1's refusal
        (exit 15), not the fold's (exit 2): the check runs first."""
        broken = os.path.join(self.tmp, 'broken.events')
        with open(broken, 'w', encoding='utf-8') as fh:
            fh.write('this is not a board\n')
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'nameless'), board=broken)
        self.assertEqual(rc, 15, out)
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'nameless'), board=os.path.join(self.tmp, 'absent.events'))
        self.assertEqual(rc, 15, out)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, 'absent.events')), 'a refusal creates nothing')

    # ---- A2 (ii) the pass -----------------------------------------------------------
    def test_ii_the_right_name_and_the_right_hash_is_filed(self):
        before = self.board_bytes()
        line = self.good_line()
        rc, out = self.run_gate(line)
        self.assertEqual(rc, 0, out)
        self.assertIn('FILED', out)
        self.assertEqual(self.board_bytes(), before + line.encode('utf-8') + b'\n')

    def test_ii_the_name_and_a_wrong_hash_is_refused_by_the_maint69_check_not_by_pf1(self):
        before = self.board_bytes()
        good = sha_of(PREFLIGHT_TEXT)
        bad = good[:10] + ('0' if good[10] != '0' else '1') + good[11:]
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'pre-flight %s sha256 %s.' % (pf_path(UNIT), bad)))
        self.assertEqual(rc, 12, out)
        self.assertIn('FILING GATE (MAINT-69)', out)
        self.assertNotIn('PRE-FLIGHT GATE', out)
        self.assertIn(good, out, 'the real figure is printed by the existing check')
        self.assertEqual(self.board_bytes(), before)

    def test_ii_another_units_preflight_file_does_not_serve(self):
        """The name is the line's OWN unit field: AWIG-OTHER's file, with its right hash, on an AWIG-DEMO line."""
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'pre-flight %s sha256 %s.' % (pf_path(OTHER_UNIT), sha_of(OTHER_TEXT))))
        self.assertRefusedPF1(rc, out, before)

    def test_ii_the_hash_is_not_computed_in_the_new_check(self):
        with open(GATE, encoding='utf-8') as fh:
            text = fh.read()
        start = text.index('pf1_gate() {')
        end = text.index('pf1_gate || exit $?')
        block = text[start:end]
        for word in ('hashlib', 'sha256sum', 'shasum', 'wc -l'):
            self.assertNotIn(word, block, 'no second hash code in the PF1 check')

    # ---- A2 (iii) nothing else moves ------------------------------------------------
    def test_iii_authored_on_a_non_awig_unit_is_filed_with_no_name(self):
        for unit in ('LIVE-PROSE', 'C9-MAINT-99', 'AWIGS-X', 'awig-lower', 'X-AWIG-Y'):
            before = self.board_bytes()
            line = self.evt(unit, 'AUTHORED', 'a plan with no pre-flight file named.')
            rc, out = self.run_gate(line)
            self.assertEqual(rc, 0, '%s: %s' % (unit, out))
            self.assertEqual(self.board_bytes(), before + line.encode('utf-8') + b'\n')

    def test_iii_every_other_verb_on_an_awig_unit_is_filed_unchanged(self):
        for verb in ('NOTED', 'RULED', 'PRE-FLIGHTED', 'CORRECTED(supersedes: 2026-01-07 RULED)'):
            before = self.board_bytes()
            line = self.evt(UNIT, verb, 'a line with no pre-flight file named.')
            rc, out = self.run_gate(line)
            self.assertEqual(rc, 0, '%s: %s' % (verb, out))
            self.assertIn('FILED', out)
            self.assertEqual(self.board_bytes(), before + line.encode('utf-8') + b'\n')

    def test_iii_a_dispatched_line_still_needs_its_authority(self):
        """The lifecycle verb switch (exit 4) is untouched and still reached for an AWIG unit."""
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'DISPATCHED', 'a dispatch with no AUTHORISED-BY.'))
        self.assertEqual(rc, 4, out)
        self.assertEqual(self.board_bytes(), before)

    def test_iii_two_runs_are_byte_equal(self):
        line = self.evt(UNIT, 'AUTHORED', 'nameless')
        a = self.run_gate(line)
        b = self.run_gate(line)
        self.assertEqual(a, b)
        self.assertEqual(self.board_bytes(), ('\n'.join(BOARD_LINES) + '\n').encode('utf-8'))

    # ---- the plants -----------------------------------------------------------------
    def test_plant_1_the_check_removed_files_the_nameless_line(self):
        gate = self.plant('1', 'pf1_gate || exit $?\n', '')
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'the plan, no premise answers named.'), gate=gate)
        self.assertEqual(rc, 0, 'with the call removed the nameless line files: so the refusal test can fail. ' + out)
        self.assertNotEqual(self.board_bytes(), before)

    def test_plant_2_the_unit_field_ignored_files_another_units_file(self):
        gate = self.plant('2', "if m.group(1) != want:", "if not m.group(1).startswith('planning/exec/preflight/'):")
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'pre-flight %s sha256 %s.' % (pf_path(OTHER_UNIT), sha_of(OTHER_TEXT))), gate=gate)
        self.assertEqual(rc, 0, 'with the unit ignored another unit file serves: so test_ii can fail. ' + out)
        self.assertNotEqual(self.board_bytes(), before)

    def test_plant_3_the_hash_not_demanded_files_a_bare_path(self):
        gate = self.plant('3', 'if HEX_RE.search(line[m.end():bound]):', 'if True:')
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'AUTHORED', 'pre-flight %s read.' % pf_path(UNIT)), gate=gate)
        self.assertEqual(rc, 0, 'with the hash not demanded a bare path files. ' + out)
        self.assertNotEqual(self.board_bytes(), before)

    def test_plant_4_the_awig_prefix_dropped_refuses_a_non_awig_authored_line(self):
        gate = self.plant('4', 'case "$pf1_unit" in AWIG-*) ;; *) return 0 ;; esac\n', '')
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt('LIVE-PROSE', 'AUTHORED', 'a plan with no pre-flight file named.'), gate=gate)
        self.assertEqual(rc, 15, 'with the prefix test dropped, a non-AWIG line is refused: so test_iii can fail. ' + out)
        self.assertEqual(self.board_bytes(), before)

    def test_plant_5_the_verb_test_dropped_refuses_a_noted_line(self):
        gate = self.plant('5', '[ "$pf1_verb" = "AUTHORED" ] || return 0\n', '')
        before = self.board_bytes()
        rc, out = self.run_gate(self.evt(UNIT, 'NOTED', 'a note with no pre-flight file named.'), gate=gate)
        self.assertEqual(rc, 15, 'with the verb test dropped, a NOTED line is refused: so test_iii can fail. ' + out)
        self.assertEqual(self.board_bytes(), before)


if __name__ == '__main__':
    unittest.main()
