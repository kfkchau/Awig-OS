# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the one writer of the package of the one decider lays the grants of an operation that a person creates, in the write of its birth, by one function that reads the record's own grants; the plants that make each check able to fail).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-CO - THE CREATED OPERATION OPENS: tools/constitution/grant_rows.py (the ONE function), tools/constitution/one_writer.py (Writer.plan, write, grants_read), experiment/shell/shell_act.py (the answer names the grants).

Plan text planning/exec/AWIG-SW6E-THE-CREATED-OPERATION-OPENS-THE-ONE-WRITER-LAYS-THE-MAKINGS-GRANTS-AT-ITS-BIRTH.md, its ADDENDUM 1 (mtr, board :13789). The plants of its A2 (a) to (f), over the made copy (AWIG_SHELL_COPY, or the finder's):
 (a) one create of X lays the birth rows, the operation's own region and the four grants in ONE write; each grant's rows equal the record's rows of one grant of the class's largest group, except the operation's name and the cite rows after the family (the test reads the record's rows by its OWN grouping, never with grant_rows' functions and never from a list);
 (b) X before the create is no thing (refused by form); after a create that lays no grant it is refused by L4; after the create with its grants it would pass citing GRANT/X/human;
 (c) after REVOKE of GRANT/X/human the act is refused by L4 again, and after its put back it passes again;
 (d) a second CREATE-OP X X stays refused (form:name-stands) and lays no row;
 (e) the writer SELECTS the group whose region is the openness law's own (the architect's mark [A1], board :13793) and the largest group is the CHECK that it is one group: a record whose class has another region as its largest group (the plant that the mark asks for), two groups of the same largest size, or no grant in force: the writer refuses naming the class and writes nothing;
 (f) over EVERY grant of each class's selected (and largest) group, the function's rows equal the record's own rows of that grant except the cite rows after the family; over every operation of those grants, its own-region rows equal the record's.
And the checks that can fail: a write whose rows the record does not read as laid is taken back (grant:not-read); a name that stands is refused (grant:name-stands); the reader's table spells a grant's names with no kind prefix; the writer and the shell hold no grant row of their own (no cite word, no scope word typed): the literals are searched in the source, and a planted source that holds one is found.
The binding read of this module (tests/suite_classes.py): tools/constitution/grant_rows.py.
"""
import ast
import collections
import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for p in (REPO, os.path.join(REPO, "experiment", "shell")):
    if p not in sys.path:
        sys.path.insert(0, p)

GRANT_ROWS_PATH = os.path.join(REPO, "tools", "constitution", "grant_rows.py")          # tools/constitution/grant_rows.py
ONE_WRITER_PATH = os.path.join(REPO, "tools", "constitution", "one_writer.py")
SHELL_ACT_PATH = os.path.join(REPO, "experiment", "shell", "shell_act.py")

from tools.constitution import grant_rows as gr          # noqa: E402
from tools.constitution import loop                       # noqa: E402
from tools.refound import line_form                       # noqa: E402
from shell_lines import ASK                               # noqa: E402


def copy_folder():
    from tools.probe import stick_copy
    try:
        path = stick_copy.copy_path()
    except Exception:
        return None
    return path if path and os.path.isdir(path) and os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(path)), "texts")) else None


COPY = copy_folder()
PLAIN_CLASSES = ("human", "ai", "program", "system")
WROTE = re.compile(r"^  wrote:   (\d+) rows at lines (\d+) to (\d+)$")
GRANT_LINE = re.compile(r"^  grant:   (GRANT/\S+)  lines (\d+) to (\d+)$")
HAND_LAID = ("OPENNESS-GRANT", "CAP-IS-LAW", "ROOT.every-thing", "draft-rule", "approve-rule", "class:grant", "RGN.")          # the words of a grant's rows: never typed in the writer, the shell or the one function (they are read from the record)


def plain(v):
    return v.value if isinstance(v, line_form.Detailed) else v


def shape(row):
    """a row as a comparable tuple: (action, its detail, object, its detail, target, its detail), the actor and the cite of the write left out."""
    out = []
    for col in ("action", "object", "target"):
        v = row.get(col)
        out += [plain(v), getattr(v, "extra", None) if isinstance(v, line_form.Detailed) else None]
    return tuple(out)


def literals_found(source):
    """-> the words of a grant's rows that a source holds as a string literal (the source is parsed: a word in a comment or a docstring is no literal of the code)."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and any(w in node.value for w in HAND_LAID) and node.value.strip() == node.value:
            found.append(node.value)
    return found


def code_literals(path):
    """-> the string literals of a source file that are no docstring: the docstring of a module, class or function is documentation."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    doc = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
            doc.add(id(node.body[0].value))
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc and any(w in n.value for w in HAND_LAID)]


# ---------------------------------------------------------------- no copy needed: the function's own refusals, and the source's one road
class TestTheFunctionAlone(unittest.TestCase):
    def test_the_openness_regions_group_is_selected_and_the_largest_group_is_only_the_check(self):
        own = gr.openness_region("ai") + ("F",)
        small = [("o", "p%d" % i, "F") for i in range(3)]
        groups = dict([(own, ["x"] * 104)] + [(k, ["y"]) for k in small])
        self.assertEqual(gr.shared_group(groups, "ai"), (own, ["x"] * 104), "the law's own region, the one largest group: selected")
        another = dict(list(groups.items()) + [(("o", "PLANTED", "F"), ["z"] * 105)])
        with self.assertRaises(gr.GrantRefused) as raised:
            gr.shared_group(another, "ai")
        self.assertEqual((raised.exception.check, raised.exception.cls), (gr.LARGEST_IS_ANOTHER_REGION, "ai"), "the largest group is another region: refused, never selected")
        self.assertIn("ai", raised.exception.words)
        tie = dict(list(groups.items()) + [(("o", "PLANTED", "F"), ["z"] * 104)])
        with self.assertRaises(gr.GrantRefused) as tied:
            gr.shared_group(tie, "ai")
        self.assertEqual((tied.exception.check, tied.exception.cls), (gr.TWO_LARGEST_GROUPS, "ai"))
        with self.assertRaises(gr.GrantRefused) as no_own:
            gr.shared_group(dict((k, v) for k, v in groups.items() if k != own), "ai")
        self.assertEqual(no_own.exception.check, gr.NO_SHARED_GROUP, "no group of the law's own region: nothing is taken because it is the largest")
        with self.assertRaises(gr.GrantRefused) as none:
            gr.shared_group({}, "program")
        self.assertEqual((none.exception.check, none.exception.cls), (gr.NO_SHARED_GROUP, "program"))

    def test_no_row_of_a_grant_is_typed_in_the_writer_the_shell_or_the_function(self):
        self.assertEqual(code_literals(GRANT_ROWS_PATH), ["ROOT.every-thing"], "the one name that grant_rows types: the class of the openness law (the architect's mark [A1] names its region as the selector); no other word of a grant's rows")
        for path in (ONE_WRITER_PATH, SHELL_ACT_PATH):
            self.assertEqual(code_literals(path), [], "%s holds a word of a grant's rows as a literal of its code: the rows are read from the record" % path)
        planted = open(GRANT_ROWS_PATH, encoding="utf-8").read() + '\nPLANTED = "OPENNESS-GRANT"\n'
        self.assertEqual(literals_found(planted), ["ROOT.every-thing", "OPENNESS-GRANT"], "a planted source that types the family is found beside the one typed name")

    def test_the_function_imports_no_tool_of_the_chain_and_opens_no_file(self):
        tree = ast.parse(open(GRANT_ROWS_PATH, encoding="utf-8").read())
        imported = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                imported |= set(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                imported |= set("%s.%s" % (n.module, a.name) for a in n.names)
        self.assertEqual(imported, {"sys", "os", "tools.constitution.loop", "tools.constitution.region_query", "tools.constitution.region_store", "tools.refound.line_form"},
                         "the standard library and the product's own modules that the shell's tree holds: the generator (rules_as_regions) and the chain's tools are not imported")
        planted = "import sys\nfrom tools.constitution import rules_as_regions\n"
        self.assertTrue([n for n in ast.walk(ast.parse(planted)) if isinstance(n, ast.ImportFrom) and n.module == "tools.constitution"], "the planted import is the kind that the census above would list")
        calls = [n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        self.assertNotIn("open", calls, "the function opens no file: the record is handed in")


# ---------------------------------------------------------------- over the made copy
def own_template(rec, cls, below):
    """THE TEST's OWN READING (grant_rows' functions are not called): the record's grants of the class born below the line, grouped by their scope's (object, target) from the rows of the rule's own lines; -> (the largest group's grants in order of birth, count of groups)."""
    groups = collections.defaultdict(list)
    names = sorted((line, name) for name, line in rec.table.births.items() if isinstance(name, str) and name.startswith("GRANT/") and name.endswith("/" + cls) and line < below and name in rec.rows)
    for _line, name in names:
        scope = {}
        for p in rec.rule_write(name)["lines"]:
            row = line_form.decode_line(rec.lines[p - 1], rec.table)[0]
            if plain(row["action"]) == "scope":
                scope[rec.axis_name(row["action"].extra)] = row["target"]
        groups[(scope["object"], scope["target"])].append(name)
    own = groups[("ROOT.every-thing@" + cls, "ROOT.every-thing.target@" + cls)]          # the test's own selector: the openness law's region, by the names that the architect's mark gives
    assert len(own) == max(len(v) for v in groups.values()) and len([v for v in groups.values() if len(v) == len(own)]) == 1, "the selected group is the one largest group"
    return own, len(groups)


def rows_of_write(rec, rule):
    """the rows of the rule's BIRTH write: its own lines up to and with its first decision row (a grant that was ended and put back holds later decision rows, which are no part of its birth)."""
    out = []
    for p in rec.rule_write(rule)["lines"]:
        out.append(line_form.decode_line(rec.lines[p - 1], rec.table)[0])
        if plain(out[-1]["action"]) == loop.DECIDE:
            break
    return out


def after_family(rows):
    """the rows with each cite row after the first left out."""
    out, seen = [], False
    for r in rows:
        if plain(r["action"]) == "cite":
            if seen:
                continue
            seen = True
        out.append(r)
    return out


@unittest.skipUnless(COPY, "the made copy (AWIG_SHELL_COPY, or the finder's) with its texts folder is not found")
class TestOverTheMadeCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import shell as sh_mod
        from tools.constitution import one_writer as ow
        from tools.constitution import declared_in_record as dr
        cls.sh_mod, cls.ow, cls.dr = sh_mod, ow, dr
        cls.sh = sh_mod.Shell(COPY)
        cls.base_lines = len(cls.sh.rec.lines)

    def say(self, line):
        return self.sh_mod.handled(self.sh, line)

    def row(self, p):
        return line_form.decode_line(self.sh.rec.lines[p - 1], self.sh.rec.table)[0]

    # ------------------------------------------------ (a) and (b): the create, its rows, its first ask
    def test_a_b_one_create_lays_birth_region_and_four_grants_and_the_ask_passes(self):
        sh, X = self.sh, "CO-A"
        before = self.say("%s owner owner ?" % X)
        self.assertEqual(before[0], "would be refused")
        self.assertIn("form:not-a-thing-of-the-axis", before[1], "before the create the operation is no thing: refused by form")
        rec0 = sh.rec
        n0 = len(rec0.lines)
        answer = self.say("CREATE-OP %s %s ?" % (X, X))
        self.assertEqual(answer[0], "would pass")
        self.assertEqual(len(sh.rec.lines), n0, "the ask at '?' writes nothing")
        grants_asked = [GRANT_LINE.match(ln) for ln in answer if GRANT_LINE.match(ln)]
        self.assertEqual([m.group(1) for m in grants_asked], ["GRANT/%s/%s" % (X, c) for c in PLAIN_CLASSES], "'?' names the four grants it would lay")
        out = self.say("CREATE-OP %s %s" % (X, X))
        self.assertEqual(out[0], "ALLOWED", out[:6])
        wrote = [WROTE.match(ln) for ln in out if WROTE.match(ln)][0]
        n_rows, first, last = int(wrote.group(1)), int(wrote.group(2)), int(wrote.group(3))
        self.assertEqual((first, last, len(sh.rec.lines)), (n0 + 1, n0 + n_rows, n0 + n_rows), "ONE write: the lines stand at the record's end, all together")
        self.assertEqual(n_rows, 3 + 2 + 4 * 13, "the birth, its kind link and its place link; the operation's own region and holds rows; four grants of thirteen rows (a grant of the record has fourteen, less the cite rows after the family)")
        grants = [(m.group(1), int(m.group(2)), int(m.group(3))) for m in (GRANT_LINE.match(ln) for ln in out) if m]
        self.assertEqual([g[0] for g in grants], ["GRANT/%s/%s" % (X, c) for c in PLAIN_CLASSES])
        self.assertEqual([(g[2] - g[1] + 1) for g in grants], [13] * 4)
        rec = sh.rec
        for p in range(first, last + 1):          # every row of the write: the hand of the owner, the one cite of the write, one time
            r = self.row(p)
            self.assertEqual((r["actor"], r["rule_cited"]), ("owner", "L21/CREATE-OP"), p)
        # (a): each grant's rows against the record's own rows of a grant of the class's largest group (the test's own grouping)
        for cls, (rule, g_first, g_last) in zip(PLAIN_CLASSES, grants):
            group, n_groups = own_template(rec, cls, below=n0 + 1)
            self.assertGreaterEqual(len(group), 100, "the largest group of %s is the shared one" % cls)
            self.assertGreater(n_groups, 1, "the class has other groups: the choice of the largest is a choice")
            template = group[0]
            top = template[len("GRANT/"):].rpartition("/")[0]
            want = [shape(r) for r in after_family(rows_of_write(rec, template))]
            made = [shape(self.row(p)) for p in range(g_first, g_last + 1)]
            swap = lambda t: tuple(x.replace("/%s/" % top, "/%s/" % X) if isinstance(x, str) and x.startswith(("GRANT/", "RGN.")) else (X if x == top else x) for x in t)
            self.assertEqual(made, [swap(w) for w in want], "the grant of %s: the record's rows of %s, the names put in, one cite" % (cls, template))
            self.assertEqual([plain(self.row(p)["target"]) for p in range(g_first, g_last + 1) if plain(self.row(p)["action"]) == "cite"], ["OPENNESS-GRANT"], "the family alone")
        # the operation's own region rows
        region_made = [shape(self.row(p)) for p in (first + 3, first + 4)]
        top_op = own_template(rec, "human", n0 + 1)[0][0][len("GRANT/"):].rpartition("/")[0]
        own = [(rl, nm, hs) for rl, ax, nm, hs in rec.own_regions_index()[top_op] if ax == "operation"][0]
        want_region = [shape(line_form.decode_line(rec.lines[p - 1], rec.table)[0]) for p in (own[0], own[2][0])]
        swap_op = lambda t: tuple(x.replace(top_op, X) if isinstance(x, str) and x.startswith("RGN.") else (X if x == top_op else x) for x in t)
        self.assertEqual(region_made, [swap_op(w) for w in want_region])
        # (b): after the create the act passes, citing the human grant
        ask = self.say("%s owner owner ?" % X)
        self.assertEqual(ask[0], "would pass", ask[:8])
        self.assertIn("GRANT/%s/human" % X, ask[1], ask[:3])
        for who in ("event-store", "owner"):
            self.assertIn("GRANT/%s/human" % X, self.say("%s %s %s ?" % (X, who, who))[1])
        # the writer's own record reads each grant in force at the next line
        at = rec.next_position()
        for c in PLAIN_CLASSES:
            scope = rec.scope_at("GRANT/%s/%s" % (X, c), at)
            self.assertEqual((scope["actor"], scope["operation"], scope["object"], scope["target"]), ("CAT.%s" % c, X, "ROOT.every-thing@%s" % c, "ROOT.every-thing.target@%s" % c))

    def test_b_a_create_that_lays_no_grant_is_refused_by_l4(self):
        sh, ow, Y = self.sh, self.ow, "CO-B"
        links = ow.rows_of(Y, None, sh.writer.rec.root)[1:]
        told = sh.told_act(ow.CREATE_OP, Y, Y, rows=ow.rows_of(Y, links, sh.writer.rec.root))
        written = sh.writer.write_create(told, ASK, links)
        self.assertIsNotNone(written.made, written.refusal)
        self.assertEqual(written.grants, [], "a write given its links (a replay) lays no grant")
        sh.rec = sh.writer.rec
        ask = self.say("%s owner owner ?" % Y)
        self.assertEqual(ask[0], "would be refused")
        self.assertIn("L4", ask[1], "no grant names the operation: L4, the baseline that the grants flip")

    # ------------------------------------------------ (c) REVOKE and the put back
    def test_c_after_revoke_the_act_is_refused_and_after_the_put_back_it_passes(self):
        X, rule = "CO-C", "GRANT/CO-C/human"
        self.assertEqual(self.say("CREATE-OP %s %s" % (X, X))[0], "ALLOWED")
        self.assertIn(rule, self.say("%s owner owner ?" % X)[1])
        revoke = self.say("REVOKE %s %s" % (rule, rule))
        self.assertEqual(revoke[0], "ALLOWED", revoke[:6])
        ended = self.say("%s owner owner ?" % X)
        self.assertEqual(ended[0], "would be refused")
        self.assertIn("L4", ended[1])
        put = self.say("GRANT CAT.human %s ROOT.every-thing@human ROOT.every-thing.target@human" % X)
        self.assertEqual(put[0], "ALLOWED", put[:6])
        back = self.say("%s owner owner ?" % X)
        self.assertEqual(back[0], "would pass")
        self.assertIn(rule, back[1])

    # ------------------------------------------------ (d) a second create
    def test_d_a_second_create_is_refused_and_writes_no_row(self):
        X = "CO-D"
        self.assertEqual(self.say("CREATE-OP %s %s" % (X, X))[0], "ALLOWED")
        n = len(self.sh.rec.lines)
        again = self.say("CREATE-OP %s %s" % (X, X))
        self.assertEqual(again[0], "REFUSED")
        self.assertIn("form:name-stands", again[1])
        self.assertEqual(len(self.sh.rec.lines), n)
        self.assertEqual([ln for ln in again if GRANT_LINE.match(ln)], [], "no grant is named, none is laid")

    # ------------------------------------------------ (e) a class with no one largest group
    def planted(self, cls, how):
        """-> a record that reads as the real one except that the scope of the class's grants is planted: 'another' moves more than half of the selected group's grants to another target, so that the largest group is ANOTHER region (the plant of the architect's mark [A1]); 'split' moves half, so that two groups tie for the largest; 'none' gives the class no grant in force."""
        real = self.sh.writer.rec
        group, _n = own_template(real, cls, below=len(real.lines) + 1)
        half = len(group) // 2
        k = half + 5 if how == "another" else half          # 'another': more than the grants that stay; 'split': half
        moved = set(group[:k])
        spare = set(group[k:k + 1]) if how == "split" and len(group) % 2 else set()          # where the count is odd, one more grant leaves to a third group (of one), so that the two largest are equal

        class Planted(object):
            def __init__(self, rec):
                self.__dict__["rec"] = rec

            def __getattr__(self, name):
                return getattr(self.rec, name)

            def scope_at(self, rule, at):
                got = self.rec.scope_at(rule, at)
                if how == "none" and rule.endswith("/" + cls):
                    return None
                if got is not None and rule in moved:
                    return dict(got, target="PLANTED")
                if got is not None and rule in spare:
                    return dict(got, target="PLANTED-ALONE")
                return got
        return Planted(real)

    def test_e_a_class_whose_largest_group_is_another_region_or_ties_or_has_no_grant_is_refused_naming_it_and_nothing_is_written(self):
        w = self.sh.writer
        real = w.rec
        for cls, how, check in (("ai", "another", gr.LARGEST_IS_ANOTHER_REGION), ("system", "split", gr.TWO_LARGEST_GROUPS), ("program", "none", gr.NO_SHARED_GROUP)):
            planted = self.planted(cls, how)
            with self.assertRaises(gr.GrantRefused) as raised:
                gr.grants_for(planted, "CO-E", len(real.lines) + 4)
            self.assertEqual((raised.exception.check, raised.exception.cls), (check, cls))
            self.assertIn(cls, raised.exception.words)
            kept = (len(w.rows), len(w.names), len(w.bare), len(real.lines))
            told = self.sh.told_act(self.ow.CREATE_OP, "CO-E", "CO-E", rows=self.ow.rows_of("CO-E", None, real.root))
            w.rec = planted
            try:
                written = w.write_create(told, ASK)
            finally:
                w.rec = real
            self.assertIsNone(written.made)
            self.assertEqual((written.refusal.check, cls in written.refusal.words), (check, True))
            self.assertEqual((len(w.rows), len(w.names), len(w.bare), len(real.lines)), kept, "nothing is written")
        self.assertEqual(gr.one_grant(real, "CO-E", "ai").rule, "GRANT/CO-E/ai", "the unplanted record gives the grant")

    def test_the_name_that_stands_is_refused(self):
        X = "CO-N"
        self.assertEqual(self.say("CREATE-OP %s %s" % (X, X))[0], "ALLOWED")
        with self.assertRaises(gr.GrantRefused) as raised:
            gr.one_grant(self.sh.writer.rec, X, "human")
        self.assertEqual(raised.exception.check, gr.NAME_STANDS)

    # ------------------------------------------------ (f) every grant of the largest group
    def test_f_over_every_grant_of_the_largest_group_the_function_gives_the_records_own_rows(self):
        rec = self.sh.writer.rec
        total = 0
        for cls in gr.classes_of(rec):
            shared = gr.shared_group(gr.groups_of(rec, cls), cls)
            key, grants = shared
            self.assertGreaterEqual(len(grants), 100)
            for g in grants:
                op = g[len("GRANT/"):].rpartition("/")[0]
                planned = gr.one_grant(rec, op, cls, standing_ok=True, shared=shared)
                want = after_family(rows_of_write(rec, g))
                self.assertEqual([shape(r) for r in planned.rows], [shape(r) for r in want], g)
                first = rec.rule_write(g)["line"]
                for name, i in planned.births:          # a name is born at the row that bears it first, as the record's own table holds it
                    self.assertEqual(rec.table.births[name], rec.rule_write(g)["lines"][i], (g, name))
                total += 1
        self.assertGreaterEqual(total, 400, "the plant is not vacuous: %d grants compared" % total)
        ops = sorted(set(g[len("GRANT/"):].rpartition("/")[0] for g, _c in gr.grant_names(rec)))
        planned = gr.one_grant(rec, ops[0], "human", standing_ok=True)
        done = 0
        for op in ops:
            rows, births = gr.operation_rows(rec, op, planned.template_op, planned.op_axis, standing_ok=True)
            own = [(rl, nm, hs) for rl, ax, nm, hs in rec.own_regions_index().get(op, ()) if ax == "operation"]
            self.assertEqual(len(own), 1, op)
            want = [line_form.decode_line(rec.lines[p - 1], rec.table)[0] for p in (own[0][0], own[0][2][0])]
            self.assertEqual([shape(r) for r in rows], [shape(r) for r in want], op)
            done += 1
        self.assertGreaterEqual(done, 100, "every operation's own region rows equal the function's")

    # ------------------------------------------------ the checks that can fail
    def test_a_write_the_record_does_not_read_as_laid_is_taken_back(self):
        w, real = self.sh.writer, self.sh.writer.rec
        kept = (len(w.rows), len(w.names), len(w.bare), len(real.lines))
        one = gr.one_grant

        def short(rec, operation, cls, **kw):          # a grant whose decision row is left out: the rule is a draft, never in force
            p = one(rec, operation, cls, **kw)
            p.rows = p.rows[:-1]
            return p
        gr.one_grant = short
        try:
            told = self.sh.told_act(self.ow.CREATE_OP, "CO-P", "CO-P", rows=self.ow.rows_of("CO-P", None, real.root))
            written = w.write_create(told, ASK)
        finally:
            gr.one_grant = one
        self.assertIsNone(written.made)
        self.assertEqual(written.refusal.check, "grant:not-read")
        self.assertEqual((len(w.rows), len(w.names), len(w.bare), len(w.rec.lines)), kept, "the rows, the names and the record are as they were")
        self.assertEqual(self.say("CREATE-OP CO-P CO-P")[0], "ALLOWED", "the unplanted write goes through after the taken-back one")

    def test_the_one_decider_decides_each_grants_write_once_at_its_own_line(self):
        real, calls = loop.decide, []

        def counting(act, record, rows=None, form=None, details=None):
            calls.append((act["operation"], act["at"], len(rows or ())))
            return real(act, record, rows, form, details=details)
        loop.decide = counting
        try:
            out = self.say("CREATE-OP CO-Q CO-Q")
        finally:
            loop.decide = real
        self.assertEqual(out[0], "ALLOWED", out[:6])
        grants = [(m.group(1), int(m.group(2))) for m in (GRANT_LINE.match(ln) for ln in out) if m]
        self.assertEqual([c[0] for c in calls], ["CREATE-OP"] + ["GRANT"] * 4, "the ask once for the birth, then the decider's own decision of each grant's write")
        self.assertEqual([c[2] for c in calls], [3] + [6] * 4, "the birth's three rows; a rule's write as the decider reads it: six rows of fourteen")
        self.assertEqual([c[1] for c in calls[1:]], [first for _rule, first in grants], "each decided at the line of its own draft row")

    def test_a_grant_the_decider_refuses_takes_the_whole_write_back(self):
        w, real = self.sh.writer, loop.decide
        kept = (len(w.rows), len(w.names), len(w.bare), len(w.rec.lines))

        def refusing(act, record, rows=None, form=None, details=None):
            v = real(act, record, rows, form, details=details)
            return dict(v, verdict="REFUSE", cite="L4", by="membership") if act["operation"] == "GRANT" else v
        loop.decide = refusing
        try:
            told = self.sh.told_act(self.ow.CREATE_OP, "CO-S", "CO-S", rows=self.ow.rows_of("CO-S", None, w.rec.root))
            written = w.write_create(told, ASK)
        finally:
            loop.decide = real
        self.assertIsNone(written.made)
        self.assertEqual(written.refusal.check, "grant:refused")
        self.assertIn("GRANT/CO-S/human", written.refusal.words)
        self.assertEqual((len(w.rows), len(w.names), len(w.bare), len(w.rec.lines)), kept, "the rows, the names and the record are as they were")
        self.assertEqual(self.say("CREATE-OP CO-S CO-S")[0], "ALLOWED", "the unplanted write goes through after the taken-back one")

    def test_the_readers_table_spells_a_grants_names_with_no_kind_prefix(self):
        X = "CO-R"
        self.assertEqual(self.say("CREATE-OP %s %s" % (X, X))[0], "ALLOWED")
        lines, _names, table = self.dr.read_copy(COPY)
        _none, _rl, rtable = self.sh.writer.build((lines, table), record=False)
        for name in ("op:" + X, "GRANT/%s/human" % X, "RGN.operation." + X, "RGN.object.GRANT/%s/ai" % X, "RGN.target.GRANT/%s/system" % X):
            self.assertIn(name, rtable.births, name)
        self.assertNotIn("op:GRANT/%s/human" % X, rtable.births)

    def test_a_record_that_holds_no_grant_lays_none(self):
        from tools.constitution import write_acts as wa
        lines, names = wa.scn.read_copy(COPY)
        n = 8000
        keep = [(i, x) for i, x in names if line_form.parse_id(i) <= n]
        rec = loop.Record(lines[:n], wa.scn.copy_table(keep, lines[:n]), axis_ids=True)
        w = self.ow.Writer(rec)
        rows, at, births, lay = w.plan("PLAIN-CO")
        self.assertIsNone(lay)
        self.assertEqual(rows, self.ow.rows_of("PLAIN-CO", None, rec.root))
        self.assertEqual(births, [("PLAIN-CO", at)])


if __name__ == "__main__":
    unittest.main()
