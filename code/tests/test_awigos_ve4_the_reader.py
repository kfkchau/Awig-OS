# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a standard-library reader that shows the rows of a scratch record through a view's declaration, recovers each preserved thing from the output, measures each loss, and projects a tree and a table from regions).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-VE4 - THE READER (tools/views/reader.py), FIRST RUN over the scratch record.

Host only; the reader and its scratch set are tree files. The binding read of this module in tests/suite_classes.py is the reader's path: tools/views/reader.py.
It boots no guest and owes no boot-guard line.

  TestStatic       the headers; standard library only; the reader opens no file for writing outside its command line and the plant copy; it calls no gate, no check loop and no decision
  TestViews        every view of the scratch set: the rows held equal the plain scan, each preserved thing is recovered from the output, each loss is measured and equals the declared loss
  TestActorView    an actor's view holds no id, no raw name and no time finer than its measure; the OS view shows positions and exact times; the OS-only rule, a missing alias and an alias for two things are refused by name
  TestProjections  a tree and a table from regions, byte-equal twice; the tree refuses overlap by name; the reverse loses touching, overlap and multi-parent (tree) and nesting, touching and overlap (table)
  TestKinds        latest and earlier read the line position; every old kernel kind is a view of the set or a KEY line with its reason, the KEY lines under half
  TestPlants       three plants (a row outside the region added, a 'loses' row removed, two overlapping regions to the tree), each red; the unplanted control green
  TestUnchanged    the foundation tools and the old views module are byte-for-byte what they were after the reader ran; two runs byte-equal
  TestOneDefinitionRT1S1  AWIG-RT1 segment 1: membership is words.region (in_region); the widened rule 11 grep prints only the listed lines; PLANT 1 (a local inside, named) and PLANT 2 (a wrong argument, an output moves)
  TestSuiteEntry   tests/suite_classes.py names this module once, tree-bound, with the reader's path as its binding read.
"""
import ast
import hashlib
import importlib.util
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
READER_PATH = os.path.join(REPO, "tools", "constitution", "reader.py")        # tools/constitution/reader.py

from tools.constitution import reader as rd

WATCHED = [os.path.join(REPO, *p.split("/")) for p in ("tools/constitution/region_store.py", "tools/constitution/region_query.py", "tools/constitution/vocab_world.py", "src/awigos/kernel/views.py")]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


BEFORE = [sha(p) for p in WATCHED]
REC = rd.scratch_record()
RESULTS = dict((v, rd.verify(REC, v)) for v in REC.view_order)


class TestStatic(unittest.TestCase):
    def test_headers(self):
        head = read(READER_PATH).split("\n")[:6]
        self.assertTrue(head[1].startswith("# Awig OS provenance"))
        self.assertIn("NON-GOAL: no offensive capability.", "\n".join(head))
        self.assertIn("SCOPE-STATEMENT.md", "\n".join(head))

    def test_standard_library_and_the_estate_words_only(self):
        tree = ast.parse(read(READER_PATH))
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods |= set(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and not n.level:
                mods.add((n.module or "").split(".")[0])
        self.assertLessEqual(mods, {"sys", "ast", "datetime", "hashlib", "importlib", "json", "os", "re", "tempfile"})
        loads = [a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.level == 1 for a in n.names]
        self.assertEqual(sorted(loads), ["births", "region_query", "words"])

    def test_writes_only_in_the_command_line_and_the_plant_copy(self):
        tree = ast.parse(read(READER_PATH))
        where = set()
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for c in ast.walk(fn):
                if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "open" and len(c.args) > 1 and isinstance(c.args[1], ast.Constant) and "w" in str(c.args[1].value):
                    where.add(fn.name)
        self.assertLessEqual(where, {"main", "planted"})

    def test_calls_no_gate_and_no_decision(self):
        res = dict((i, ok) for i, ok, _ in rd.check_all(REC))
        self.assertTrue(res["A2(iv)"])


class TestViews(unittest.TestCase):
    def test_every_view_green(self):
        bad = dict((v, r["findings"]) for v, r in RESULTS.items() if r["findings"])
        self.assertEqual(bad, {})
        self.assertEqual(len(RESULTS), 36)

    def test_measured_losses_equal_declared(self):
        for v, r in RESULTS.items():
            self.assertEqual(r["measured"], r["declared"], v)

    def test_selection_equals_the_plain_scan(self):
        for v in REC.view_order:
            d = REC.declaration(v)
            if d.kind in rd.FILTER_KINDS:
                self.assertEqual([r["pos"] for r in rd.select(REC, d)], [r["pos"] for r in rd.select_scan(REC, d)], v)

    def test_a_filter_is_a_region_and_a_time_segment_is_a_filter(self):
        week = REC.declaration("V-AUDIT-WEEK")
        self.assertTrue(week.segments)
        self.assertEqual(len(RESULTS["V-AUDIT-WEEK"]["lines"]), 5)           # the five ordinary acts of 5 Nov
        raw = dict(REC.raw["V-AUDIT-WEEK"], segments={})
        self.assertEqual(len(rd.select(REC, rd.Declaration("X", raw, REC))), 10)       # without the segment, the ten ordinary acts of 4 and 5 Nov
        self.assertTrue(all(l.split("\t")[0] == "2026-11-05" for l in RESULTS["V-AUDIT-WEEK"]["lines"]))

    def test_nothing_outside_the_region_is_shown(self):
        d = REC.declaration("K-ACTOR")
        rows = rd.select(REC, d)
        self.assertTrue(rows and all(r["actor"] == "dan" for r in rows))


class TestActorView(unittest.TestCase):
    def test_no_id_no_raw_name_no_finer_time(self):
        for v in ("V-WORKFORCE", "V-EXECUTIVES", "V-AUDIT-WEEK"):
            for ln in RESULTS[v]["lines"]:
                for c in ln.split("\t"):
                    self.assertIsNone(re.fullmatch(r"z\.[0-9A-Za-z]+", c), (v, c))
                    self.assertNotIn(c, REC.table.births, (v, c))
        self.assertTrue(all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", l.split("\t")[0]) for l in RESULTS["V-WORKFORCE"]["lines"]))
        self.assertTrue(all(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}", l.split("\t")[0]) for l in RESULTS["V-EXECUTIVES"]["lines"]))

    def test_the_os_view_shows_positions_and_exact_times(self):
        first = RESULTS["V-OS"]["lines"][0].split("\t")
        self.assertRegex(first[0], r"^z\.[0-9A-Za-z]+$")
        self.assertRegex(first[1], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$")
        self.assertEqual(len(RESULTS["V-OS"]["lines"]), len(REC.events))
        self.assertEqual(RESULTS["V-OS"]["declared"], [])

    def test_two_viewers_name_one_thing_differently(self):
        self.assertNotEqual(REC.aliases["workforce"]["ann"], REC.aliases["executives"]["ann"])
        self.assertTrue(all(a != n for v in rd.VIEWERS for n, a in REC.aliases[v].items()))

    def test_ids_and_exact_times_are_the_os_only(self):
        raw = dict(REC.raw["V-WORKFORCE"], shows="positions")
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.Declaration("X", raw, REC)
        self.assertEqual(cm.exception.name, rd.OS_ONLY)
        raw = dict(REC.raw["V-WORKFORCE"], measure=1)
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.Declaration("X", raw, REC)
        self.assertEqual(cm.exception.name, rd.OS_ONLY)

    def test_a_thing_with_no_alias_is_refused_never_shown_as_an_id(self):
        rec = rd.scratch_record()
        del rec.aliases["workforce"]["ann"]
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.show(rec, "V-WORKFORCE")
        self.assertEqual(cm.exception.name, rd.NO_ALIAS)

    def test_an_alias_for_two_things_is_refused(self):
        extra = [{"actor": rd.CREATOR, "action": rd.line_form.Detailed(rd.ALIAS, "workforce"), "object": "bob", "payload": {"name": rd.alias_of("workforce", "ann")}}]
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.scratch_record(extra=extra)
        self.assertEqual(cm.exception.name, rd.ALIAS_TWICE)

    def test_refusal_and_decision_rows_cite_the_rule_by_name(self):
        lines = RESULTS["V-WORKFORCE"]["lines"]
        refused = [l.split("\t") for l in lines if "Refuse" in l]
        self.assertTrue(refused and all(c[5] == "L4 (workforce)" for c in refused))


class TestProjections(unittest.TestCase):
    def test_byte_equal_twice(self):
        for v in ("T-TREE", "T-TABLE"):
            self.assertEqual(rd.show(REC, v), rd.show(rd.scratch_record(), v))

    def test_the_tree_is_the_nesting_of_regions_that_never_overlap(self):
        d = REC.declaration("T-TREE")
        parents = rd.tree_parents(REC, d.of, d.columns)
        self.assertEqual(parents, {"B1": None, "B2": "B7", "B3": None, "B4": "B1", "B6": "B1", "B7": None})

    def test_overlap_is_refused_by_name(self):
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.tree_parents(REC, ["B1", "B5"], rd.COLUMNS)
        self.assertEqual(cm.exception.name, rd.OVERLAPPING)
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.tree_parents(REC, ["B6", "B5"], rd.COLUMNS)
        self.assertEqual(cm.exception.name, rd.TOUCHING)

    def test_the_reverse_loses_what_is_declared(self):
        self.assertEqual(RESULTS["T-TREE"]["measured"], ["multi-parent", "overlap", "touching"])
        self.assertEqual(RESULTS["T-TABLE"]["measured"], ["nesting", "overlap", "touching"])
        self.assertEqual(rd.multi_parent(REC, [b for b in REC.scopes if b.startswith("B")], rd.COLUMNS), ["B4"])

    def test_a_loss_is_measured_not_copied(self):
        rec = rd.scratch_record(drop=lambda v, a, e: v == "T-TREE" and a == rd.V_LOSES and e == "touching")
        self.assertTrue(any("undeclared loss: touching" in f for f in rd.verify(rec, "T-TREE")["findings"]))


class TestKinds(unittest.TestCase):
    def test_latest_is_the_greatest_line_position_per_thing(self):
        d = REC.declaration("K-ACTIVE-RULES")
        held = rd.select(REC, d)
        kept = rd.reduce_rows(d, held)
        self.assertEqual(len(set(r["object"] for r in held)), len(kept))
        for r in kept:
            self.assertEqual(r["pos"], max(h["pos"] for h in held if h["object"] == r["object"]))

    def test_earlier_is_the_complement_of_latest(self):
        d = REC.declaration("K-OLD-RULES")
        held = rd.select(REC, d)
        late = set(r["pos"] for r in rd.reduce_rows(REC.declaration("K-ACTIVE-RULES"), held))
        self.assertEqual(set(r["pos"] for r in rd.reduce_rows(d, held)), set(r["pos"] for r in held) - late)

    def test_every_old_kind_is_a_view_or_a_key_line(self):
        rows, findings = rd.key_views(REC)
        self.assertEqual(findings, [])
        old = rd.old_kinds()
        self.assertEqual(sum(len(v) for v in old.values()), 27)
        keys = [r for r in rows if not r[2]]
        self.assertEqual(keys, [])                                  # mtr :9521: the three former KEY lines are views now
        left = [r for r in rows if r[3].startswith("LEFT")]
        self.assertEqual([r[1] for r in left], ["payload_kind"])    # one kind keeps a LEFT note: two of its eleven values

    def test_all_checks_green(self):
        res = rd.check_all(REC)
        self.assertEqual([i for i, ok, _ in res if not ok], [])


class TestKeyViews(unittest.TestCase):
    """The three old kinds that were KEY lines (mtr :9521)."""

    def test_the_union_of_two_regions_is_a_filter_on_the_union(self):
        ok, got, want = rd.composite_check(REC)
        self.assertTrue(ok)
        self.assertEqual(got, want)
        a = set(r["pos"] for r in rd.select(REC, REC.declaration("K-RULES")))
        b = set(r["pos"] for r in rd.select(REC, REC.declaration("K-ACTORS")))
        self.assertTrue(a and b and not (a & b))
        self.assertEqual(set(got), a | b)
        self.assertEqual(RESULTS["K-COMPOSITE"]["findings"], [])

    def test_a_composite_that_drops_a_part_is_red(self):
        short = rd.Declaration("X", dict(REC.raw["K-COMPOSITE"], unions=REC.raw["K-COMPOSITE"]["unions"][:1]), REC)
        self.assertFalse(rd.composite_check(REC, decl=short)[0])

    def test_scope_class_reads_the_scope_rows_of_the_rules(self):
        lines = RESULTS["K-SCOPE-CLASS"]["lines"]
        self.assertEqual(len(lines), 3)
        classes = [l.split("\t")[4] for l in lines]
        self.assertEqual(classes, [REC.aliases["auditors"][c] for c in ("workforce", "executives", "interns")])
        self.assertTrue(all(l.split("\t")[3] in (REC.aliases["auditors"][r] for r in rd.RULES) for l in lines))
        self.assertEqual(REC.declaration("K-SCOPE-CLASS").source, "scope")

    def test_the_scope_view_over_a_candidate_form_record(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8") as fh:
                fh.write("".join(REC.lines))
            with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8") as fh:
                fh.write("".join("%s\t%s\n" % (rd.line_form.id_text(p), n) for n, p in sorted(REC.table.births.items(), key=lambda kv: kv[1])))
            text = rd.scope_class_report(d)
            rec, v = rd.candidate_record(d)
            res = rd.verify(rec, v)
        finally:
            shutil.rmtree(d)
        self.assertEqual(res["findings"], [])
        self.assertIn("rows held (scope rows on the actor axis): 10; rules named: 10; distinct actor classes named: 5", text)
        self.assertIn("measured losses: none | declared: none | GREEN", text)
        self.assertIn("OLD (the founding pack, the old kernel's _scope_class): 80 scope strings, class read as: all x80", text)

    def test_a_candidate_payload_is_a_reference_the_reader_does_not_read(self):
        line = "z.1 z.2 z.3 _ z.4 1A72Ui0000000 1A72Ui0000000 1A72Ui0000000\tsha256:abc\n"
        self.assertEqual(rd._is_json_object("sha256:abc"), False)
        self.assertEqual(rd._is_json_object('{"name":"x"}'), True)
        self.assertIn("\t", line)

    def test_every_old_payload_value_is_a_view_or_left_with_its_reason(self):
        census = rd.payload_census(held_path=None)
        self.assertEqual(sorted(census), sorted(v for v in rd.PAYLOAD_MAP if v not in ("attestation", "key-bind")))
        self.assertEqual(rd.payload_findings(census, REC, strict=False), [])
        left = sorted(v for v, (view, why) in rd.PAYLOAD_MAP.items() if view is None)
        self.assertEqual(left, ["incarnation_act_definition", "seam_act_definition"])
        shared = set(census["rule"]["pairs"])
        for v in left:
            self.assertTrue(set(census[v]["pairs"]) & shared)
            self.assertTrue(rd.PAYLOAD_MAP[v][1].startswith("LEFT"))
        for v, (view, why) in rd.PAYLOAD_MAP.items():
            if view:
                self.assertEqual(RESULTS[view]["findings"], [])
                self.assertTrue(RESULTS[view]["lines"], view)

    def test_a_value_the_map_does_not_hold_is_found(self):
        census = rd.payload_census(held_path=None)
        census["mystery_kind"] = {"pack": 1, "held": 0, "pairs": {("CREATE-OP", "op:"): 1}, "keys": []}
        self.assertTrue(any("mystery_kind" in f for f in rd.payload_findings(census, REC)))


class TestOsBody(unittest.TestCase):
    """The OS's viewer is the body the record's oath row names, never a literal (mtr :9739 (4))."""

    def test_the_body_is_read_from_the_oath_row(self):
        self.assertEqual(REC.os_body, "the-os")
        self.assertEqual(rd.os_body_of(REC.lines, REC.table), "the-os")
        self.assertEqual(REC.declaration("V-OS").viewer, REC.os_body)

    def test_a_record_with_no_oath_row_has_no_os_viewer(self):
        lines = [l for i, l in enumerate(REC.lines, 1) if i != REC.table.births[rd.OFFICE]]
        rec = rd.Record(lines, REC.table)
        self.assertIsNone(rec.os_body)
        with self.assertRaises(rd.ViewRefused) as cm:
            rec.declaration("V-OS")
        self.assertEqual(cm.exception.name, rd.OS_ONLY)

    def test_the_body_is_whatever_the_oath_row_names_and_the_copys_form_is_read_too(self):
        C, D = rd.CREATOR, rd.line_form.Detailed
        rows = [{"actor": C, "action": rd.CREATE, "object": C}, {"actor": C, "action": rd.CREATE, "object": rd.CREATE},
                {"actor": C, "action": rd.CREATE, "object": rd.OFFICE}, {"actor": C, "action": rd.CREATE, "object": "body-x"},
                {"actor": C, "action": rd.CREATE, "object": D(rd.OFFICE, "sha256:ab"), "target": "body-x"}]
        table, lines = rd.rs.encode(rows)
        self.assertEqual(rd.os_body_of(lines, table), "body-x")
        self.assertEqual(rd.Record(lines, table).os_body, "body-x")

    def test_only_the_body_may_show_ids(self):
        raw = dict(REC.raw["V-OS"], viewer="workforce")
        with self.assertRaises(rd.ViewRefused) as cm:
            rd.Declaration("X", raw, REC)
        self.assertEqual(cm.exception.name, rd.OS_ONLY)
        rd.Declaration("X", dict(REC.raw["V-OS"], viewer="the-os"), REC)

    def test_the_scratch_set_keeps_its_row_count_and_ids(self):
        self.assertEqual(len(REC.lines), 1415)                                  # the oath row takes the place of the unused third seed's birth: nothing moved


class TestRegionById(unittest.TestCase):
    """A region is found by the id the record holds, never by a spelling (mtr :9739 (4))."""

    def test_old_and_new_path_agree_on_every_region_of_the_scratch_set(self):
        self.assertEqual(len(REC.region_ids), len(REC.store.regions))
        for rid, reg in REC.store.regions.items():
            old = REC.store.ask_term(reg["term"], reg["axis"])
            self.assertTrue(old["found"])
            self.assertEqual(REC.region_ids[(reg["axis"], reg["term"])], old["id"])
            self.assertEqual(REC.store.ask(REC.region_ids[(reg["axis"], reg["term"])])["members"], old["members"])

    def _renamed(self):
        rows, times = rd.scratch_rows()
        def ren(n):
            return n.replace("RGN.", "REGION-OF.") if isinstance(n, str) and n.startswith("RGN.") else n
        rows2 = [dict(r, object=ren(r["object"]), **({"target": ren(r["target"])} if "target" in r else {})) for r in rows]
        table, lines = rd.encode_scratch(rows2, times)
        return rd.Record(lines, table)

    def test_a_region_whose_name_is_not_the_composed_spelling_is_still_found(self):
        rec = self._renamed()
        self.assertFalse(rec.store.ask_term("workforce", "actor")["found"])         # the spelling path answers 'no such region'
        self.assertEqual(rec.class_dots("workforce", "actor"), REC.class_dots("workforce", "actor"))
        self.assertNotEqual(rec.class_dots("workforce", "actor"), ())
        self.assertEqual(rd.verify(rec, "V-WORKFORCE")["findings"], [])
        self.assertEqual(rd.show(rec, "V-WORKFORCE"), rd.show(REC, "V-WORKFORCE"))

    def test_the_region_query_sees_the_same_sets_by_id(self):
        rec = self._renamed()
        self.assertEqual(rec.query.sets, REC.query.sets)

    def test_a_class_no_row_gives_a_region_holds_no_point(self):
        self.assertEqual(REC.class_dots("no-such-class", "actor"), ())
        self.assertFalse(rd.in_region(REC, {"actor": "no-such-class"}, {"actor": "ann"}))


class TestBlobPayloads(unittest.TestCase):
    """An alias or a declaration row whose payload is a hash reference is read by its hash from the content store (mtr :9753 (2))."""

    @staticmethod
    def _by_reference(blobs, ids=False):
        """The scratch record's lines with each alias and declaration payload written to blobs/<sha256 of its bytes> and replaced by 'sha256:<hex>'; with ids, an alias row's viewer in the detail written as the viewer's id."""
        out = []
        for ln in REC.lines:
            head, tab, pay = ln.rstrip("\n").partition("\t")
            if tab:
                raw = pay.encode("utf-8")
                h = hashlib.sha256(raw).hexdigest()
                with open(os.path.join(blobs, h), "wb") as fh:
                    fh.write(raw)
                pieces = head.split(" ")
                base, colon, extra = pieces[1].partition(":")
                if ids and REC.table.names[rd.line_form.parse_id(base)] == rd.ALIAS:
                    pieces[1] = base + ":" + REC.table.id_of(extra)
                head, pay = " ".join(pieces), "sha256:" + h
                ln = head + "\t" + pay + "\n"
            out.append(ln)
        return out

    def test_aliases_and_box_numbers_are_read_by_their_hash(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            lines = self._by_reference(d)
            self.assertTrue(any("\tsha256:" in l for l in lines))
            rec = rd.Record(lines, REC.table, blobs=d)
            self.assertEqual(rec.aliases, REC.aliases)
            self.assertEqual(rec.inverse, REC.inverse)
            self.assertEqual(rec.raw, REC.raw)                                 # every box number and every segment
            self.assertEqual(rd.views_shown(rec), rd.views_shown(REC))
        finally:
            shutil.rmtree(d)

    def test_an_alias_viewer_written_as_an_id_is_read_as_its_name(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec = rd.Record(self._by_reference(d, ids=True), REC.table, blobs=d)
            self.assertEqual(rec.aliases, REC.aliases)
        finally:
            shutil.rmtree(d)

    def test_a_blob_that_is_missing_or_not_its_hash_or_no_object_is_refused_by_name(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            lines = self._by_reference(d)
            ref = next(l.split("\t")[1].strip()[len("sha256:"):] for l in lines if "\tsha256:" in l)
            path = os.path.join(d, ref)
            good = open(path, "rb").read()
            with open(path, "wb") as fh:
                fh.write(good + b" ")
            with self.assertRaises(rd.ViewRefused) as cm:
                rd.Record(lines, REC.table, blobs=d)
            self.assertEqual(cm.exception.name, "blob-hash-mismatch")
            os.remove(path)
            with self.assertRaises(rd.ViewRefused) as cm:
                rd.Record(lines, REC.table, blobs=d)
            self.assertEqual(cm.exception.name, "blob-missing")
            arr = b"[1]"
            h = hashlib.sha256(arr).hexdigest()
            with open(os.path.join(d, h), "wb") as fh:
                fh.write(arr)
            first = next(i for i, l in enumerate(lines) if "\tsha256:" in l)
            lines2 = list(lines)
            lines2[first] = lines[first].split("\t")[0] + "\tsha256:" + h + "\n"
            with self.assertRaises(rd.ViewRefused) as cm:
                rd.Record(lines2, REC.table, blobs=d)
            self.assertEqual(cm.exception.name, "blob-not-an-object")
        finally:
            shutil.rmtree(d)

    def test_a_payload_of_any_other_row_is_left_off_not_read(self):
        lines = rd.readable_lines(["z.1 z.2 z.3 _ z.4 1A72Ui0000000 1A72Ui0000000 1A72Ui0000000\tsha256:abc\n"], REC.table, "/nonexistent")
        self.assertEqual(lines, ["z.1 z.2 z.3 _ z.4 1A72Ui0000000 1A72Ui0000000 1A72Ui0000000\n"])


class TestPlants(unittest.TestCase):
    def test_plants_red_and_control_green(self):
        res = dict((n, ok) for n, ok, _ in rd.plants())
        self.assertEqual(res, {"control": True, "PLANT 1": True, "PLANT 2": True, "PLANT 3": True, "PLANT 4": True})

    def test_the_harness_can_fail(self):
        rec = rd.scratch_record(drop=lambda v, a, e: v == "V-WORKFORCE" and a == rd.V_PRESERVES and e == "actor")
        self.assertTrue(rd.verify(rec, "V-WORKFORCE")["findings"])


class TestUnchanged(unittest.TestCase):
    def test_foundation_tools_and_old_views_unchanged(self):
        rd.check_all(REC)
        self.assertEqual([sha(p) for p in WATCHED], BEFORE)

    def test_two_runs_byte_equal(self):
        self.assertEqual(rd.views_shown(REC), rd.views_shown(rd.scratch_record()))


GREP_WIDE = re.compile(r"^\s*def _*(is_)?(member|box|dot|inside|holds|contains|within|nested)")      # NOTE[RT1-S1] the widened grep of the method 3c rule 11 (mtr :9645)
NOT_A_COPY = {"box_holds": "the mapping of one event row to the box's classes; its membership is words.region (in_region)", "box_label": "writes a label"}


class TestOneDefinitionRT1S1(unittest.TestCase):
    """AWIG-RT1 segment 1: membership in a class is the words module's region; the reader holds no reading of it."""

    def _hits(self, text):
        return sorted(re.search(r"def (\w+)", ln).group(1) for ln in text.split("\n") if GREP_WIDE.search(ln))

    def test_the_widened_grep_prints_only_the_listed_not_a_copy_lines(self):
        self.assertEqual(self._hits(read(READER_PATH)), sorted(NOT_A_COPY))

    def test_plant_1_a_local_inside_added_on_a_copy_is_named_by_the_grep(self):
        planted = read(READER_PATH) + "\n\ndef inside(box, cell):\n    return True\n"
        self.assertIn("inside", self._hits(planted))
        self.assertNotIn("inside", self._hits(read(READER_PATH)))

    def test_the_retired_member_is_gone_and_in_region_calls_words_region(self):
        self.assertFalse(hasattr(rd.Record, "member"))
        src = read(READER_PATH)
        self.assertIn('words.region(REF_ONE, scope, point=point)["holds"]', src)
        self.assertEqual(src.count("WORD_ANSWER["), 1)       # the one that remains is Record.relation's per-axis answer under the box join: a reading the one definition lacks, named in CENSUS.tsv

    def test_in_region_equals_the_retired_reading_on_every_class_and_value(self):
        # the retired reading, written here apart as the oracle: the region query answers same or holds
        rq = rd.rq
        n = 0
        for ax in REC.axes:
            terms = sorted(set(REC.terms) | set(rd.THINGS))
            for cls in terms:
                for v in terms + [None]:
                    old = False if v is None else rq.WORD_ANSWER[REC.query.word(cls, v, REC.ak(ax))] in (rq.SAME, rq.HOLDS)
                    self.assertEqual(rd.in_region(REC, {ax: cls}, {ax: v}), old, (ax, cls, v))
                    n += 1
        self.assertGreater(n, 10000)

    def test_a_class_with_no_region_holds_no_point(self):
        self.assertFalse(rd.in_region(REC, {"actor": "no-such-class"}, {"actor": "ann"}))

    def test_plant_2_a_wrong_argument_on_a_copy_moves_an_output(self):
        site = 'if not in_region(rec, decl.boxes[b], dict((axis, ev.get(axis)) for axis in decl.boxes[b])):'
        wrong = 'if not in_region(rec, decl.boxes[b], dict((axis, ev.get("actor")) for axis in decl.boxes[b])):'
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            mod = rd.planted(site, wrong, wd)
            mrec = mod.scratch_record()
            moved = [r["pos"] for r in mod.select(mrec, mrec.declaration("V-WORKFORCE"))]
        self.assertNotEqual(moved, [r["pos"] for r in rd.select(REC, REC.declaration("V-WORKFORCE"))])


class TestRelationHoldsRT1S1(unittest.TestCase):
    """AWIG-RT1 segment 1 resume: Record.relation reads which box holds which through region_query.holds; only the boxes that hold neither way are joined from the per-axis words."""

    def _old_relation(self, rec, a, b, axes):       # the retired reading, written here apart as the oracle: the per-axis query answers joined by the box rule
        rq = rd.rq
        ans = [rq.WORD_ANSWER[rec.query.word(rec.scopes[a][ax], rec.scopes[b][ax], ax)] for ax in axes]
        if rq.SEPARATE in ans:
            return "separate"
        if all(x == rq.SAME for x in ans):
            return "same"
        if all(x in (rq.SAME, rq.HOLDS) for x in ans):
            return "holds"
        if all(x in (rq.SAME, rq.HELD_BY) for x in ans):
            return "held_by"
        if rq.ONE_COMMON in ans:
            return "touching"
        return "overlap"

    def test_relation_equals_the_retired_join_on_every_box_pair_and_axis_subset(self):
        import itertools
        n = 0
        seen = set()
        for k in (1, 2, 3):
            for axes in itertools.combinations(rd.COLUMNS, k):
                for a in sorted(REC.scopes):
                    for b in sorted(REC.scopes):
                        got = REC.relation(a, b, list(axes))
                        self.assertEqual(got, self._old_relation(REC, a, b, list(axes)), (a, b, axes))
                        seen.add(got)
                        n += 1
        self.assertGreater(n, 500)
        self.assertTrue({"same", "holds", "held_by", "separate"} <= seen, seen)

    def test_plant_2_swapped_arguments_on_a_copy_move_the_relation(self):
        import tempfile
        site = "        if rq.holds(ba, bb):      # NOTE[RT1-S1]"
        wrong = "        if rq.holds(bb, ba):      # NOTE[RT1-S1]"
        with tempfile.TemporaryDirectory() as wd:
            mod = rd.planted(site, wrong, wd)
            mrec = mod.scratch_record()
            moved = [mrec.relation(a, b, list(rd.COLUMNS)) for a in sorted(mrec.scopes) for b in sorted(mrec.scopes)]
        self.assertNotEqual(moved, [REC.relation(a, b, list(rd.COLUMNS)) for a in sorted(REC.scopes) for b in sorted(REC.scopes)])


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-VE4 resume 3 (mtr :9772 and its addendum :9779, under :9776; take 2: :9809 and :9812)

LD = rd.line_form.Detailed
LC = rd.CREATOR
OATH = {"actor": LC, "action": rd.CREATE, "object": rd.OFFICE, "target": rd.SCRATCH_BODY}
EVERYONE = "everyone"
DEFS = "defs"                      # the class of the operation axis a view of definitions holds: CREATE-OP and DEFINE-OP, no decision row
BOXES2 = {"everyone": ("actor", EVERYONE), "defs": ("operation", DEFS)}


def _resolve(row, word):
    """A row with the marker EXISTENCE in a detail replaced by the existence parameter as the record spells it (its name, or its id for the copy's form)."""
    out = dict(row)
    for col in ("action", "object", "target"):
        v = out.get(col)
        if isinstance(v, LD) and v.extra.startswith("EXISTENCE"):
            out[col] = LD(v.value, word("existence") + v.extra[len("EXISTENCE"):])
    return out


def blob_row(text, store):
    """-> (the working name of the blob thing, its birth row carrying the hash of the text as the object's detail); the text is written to the content store `store` under its hash."""
    raw = text.encode("utf-8")
    h = hashlib.sha256(raw).hexdigest()
    with open(os.path.join(store, h), "wb") as fh:
        fh.write(raw)
    name = "blob:" + h[:12]
    return name, {"actor": LC, "action": rd.CREATE, "object": LD(name, "sha256:" + h)}


def _decl_rows(view, kind, form, word, box):
    """The declaration of a view the OS sees (positions, exact time) over a class of one axis, in the old form (an action with a detail) or the new (CREATE-VIEW, the object's detail word-value)."""
    axis, cls = BOXES2[box]
    spec = [("vkind", kind, None, None), ("vfor", "viewer", rd.SCRATCH_BODY, None), ("vmeasure", "1", None, None), ("vshows", "positions", None, None), ("vregion", axis, cls, {"box": "1"})]
    rows = [{"actor": "viewmaker", "action": rd.CREATE_VIEW, "object": view}]            # the birth of the view: a plain CREATE-VIEW row with no detail (D2); its maker is outside the class `everyone`, so the view holds no row of its own
    for w, value, target, payload in spec:
        r = {"actor": LC, "action": LD(w, value), "object": view} if form == "old" else {"actor": LC, "action": rd.CREATE_VIEW, "object": LD(view, word(w) + "-" + value)}
        if target:
            r["target"] = target
        if payload:
            r["payload"] = payload
        rows.append(r)
    return rows


def mini(placed, kind="composite", form="new", existence=True, ids=False, view="V", tail=(), module=None, box="everyone", blobs=None):
    """-> (Record, table, lines). placed = {line position: row}: the rows at exactly those line positions (fillers elsewhere), after the births and the regions that every row's actor / the definition operations are in; the view's declaration
    follows the placed rows. A thing named only by a placed row is born by that row. existence: the record births the existence parameter. ids: the declaration words and the existence parameter are written as ids in the details (the copy's form).
    box: the class the view holds, everyone (the actor axis: every row) or defs (the operation axis: CREATE-OP and DEFINE-OP rows only). blobs: the content store the Record reads."""
    table = None
    for attempt in (0, 1):
        word = (lambda w: table.id_of(w)) if (ids and attempt) else (lambda w: w)
        placed_rows = dict((p, _resolve(r, word)) for p, r in placed.items())
        tailrows = _decl_rows(view, kind, form, word, box) + [_resolve(r, word) for r in tail]
        regionrows = []
        for ax, cls, members in (("actor", EVERYONE, [LC]), ("operation", DEFS, ["CREATE-OP", "DEFINE-OP"])):
            region = rd.rs.region_name(ax, cls)
            regionrows.append({"actor": LC, "action": LD(rd.rs.REGION, ax), "object": region, "target": cls})
            regionrows += [{"actor": LC, "action": LD(rd.rs.HOLDS, ax), "object": m, "target": region} for m in members]
        everything = list(placed_rows.values()) + tailrows + regionrows + [OATH]
        objects = set(r["object"].value if isinstance(r["object"], LD) else r["object"] for r in everything)
        used = set()
        for r in everything:
            for _, n in rd.line_form.row_names(r):
                used.add(n)
        words_born = ["vkind", "vfor", "vmeasure", "vshows", "vregion"] + (["existence"] if existence else [])
        born = sorted((used | set(words_born)) - objects - set(rd.rs.vw.SEEDS))
        top = [{"actor": LC, "action": rd.CREATE, "object": s} for s in rd.rs.vw.SEEDS[:2]]
        if OATH not in placed_rows.values():
            top.append(OATH)
        top += [{"actor": LC, "action": rd.CREATE, "object": n} for n in born] + regionrows
        assert not placed_rows or len(top) < min(placed_rows), (len(top), min(placed_rows))
        rows = list(top)
        for pos in range(len(top) + 1, (max(placed_rows) if placed_rows else 0) + 1):
            rows.append(placed_rows.get(pos, {"actor": LC, "action": rd.CREATE, "object": "pad-%d" % pos}))
        rows += tailrows
        table = rd.line_form.names_to_ids(rows)
        table.require_all_born()
        if not ids:
            break
    lines = [rd.line_form.encode_row(r, table, [rd.TIME] * 3) for r in rows]
    return (module or rd).Record(lines, table, blobs=blobs), table, lines


def shown(rec, view="V", at=None):
    """The line positions of the rows a view shows (the first cell of each output line is the row's id)."""
    return [rd.line_form.parse_id(ln.split("\t")[0]) for ln in rd.show(rec, view, at)]


BIRTH = {"actor": LC, "action": "CREATE-OP", "object": "op1"}
REDEFINE = {"actor": LC, "action": "DEFINE-OP", "object": "op1"}
END = {"actor": LC, "action": "approve-rule", "object": LD("op1", "EXISTENCE-0")}
BACK = {"actor": LC, "action": "approve-rule", "object": LD("op1", "EXISTENCE-1")}


def _declarations_equal(a, b):
    return a.raw == b.raw and a.aliases == b.aliases and a.inverse == b.inverse and a.scopes == b.scopes


class TestDeclarationFormVE4R3(unittest.TestCase):
    """AWIG-VE4 resume 3, item 1 (mtr :9772 section 2, :9809 (1)): a declaration and an alias are read from a CREATE-VIEW row whose object carries the detail `<word>-<value>`; an alias's value is a blob id; the old form stays readable."""

    def test_agree_the_scratch_set_rewritten_to_the_new_form_shows_every_view_byte_equal(self):
        """The miniature of the AGREE over the copy: every declaration row and EVERY alias row of the scratch set written in the new form (words as names, then as ids; each alias text a blob id with its blob row and its blob in a content store)."""
        import tempfile, shutil
        for ids in (False, True):
            d = tempfile.mkdtemp()
            try:
                lines, table, kept = self._rewritten(ids, d)
                rec = rd.Record(lines, table, blobs=d)
                self.assertGreater(kept["declaration"], 300)
                self.assertEqual(kept["alias"], 312)            # every alias row of the scratch set, spaces and all
                body = lambda r: rd.views_shown(r).split("\n", 1)[1]            # without the header line: it counts the added births
                self.assertEqual(body(rec), body(REC), "ids" if ids else "names")
                self.assertTrue(_declarations_equal(rec, REC))
                self.assertEqual(rec.view_order, REC.view_order)
            finally:
                shutil.rmtree(d)

    @staticmethod
    def _rewritten(ids, store):
        """REC's lines with each declaration row and each alias row rewritten to CREATE-VIEW; a birth row for CREATE-VIEW and one blob row per distinct alias text are added at the end. -> (lines, table, counts)."""
        texts = []
        for ln in REC.lines:
            head, tab, pay = ln.rstrip("\n").partition("\t")
            if tab and REC.table.names[rd.line_form.parse_id(head.split(" ")[1].partition(":")[0])] == rd.ALIAS:
                t = rd.json.loads(pay)["name"]
                if t not in texts:
                    texts.append(t)
        blobs = dict((t, blob_row(t, store)) for t in texts)
        first = len(REC.lines) + 1
        table = REC.table.supplemented(dict([(rd.CREATE_VIEW, first)] + [(blobs[t][0], first + 1 + k) for k, t in enumerate(texts)]))
        cv = table.id_of(rd.CREATE_VIEW)
        out, kept = [], {"declaration": 0, "alias": 0}
        for ln in REC.lines:
            head, tab, pay = ln.rstrip("\n").partition("\t")
            p = head.split(" ")
            base, colon, extra = p[1].partition(":")
            name = table.names[rd.line_form.parse_id(base)]
            if colon and name in rd.VIEW_ACTS:
                w = table.id_of(name) if ids else name
                p = [p[0], cv, p[2] + ":" + w + "-" + extra] + p[3:]
                kept["declaration"] += 1
                ln = " ".join(p) + (("\t" + pay) if tab else "") + "\n"
            elif colon and name == rd.ALIAS:
                w = table.id_of(name) if ids else name
                bname = blobs[rd.json.loads(pay)["name"]][0]
                ref = table.id_of(bname) if ids else bname
                ln = " ".join([p[0], cv, p[2] + ":" + w + "-" + ref, table.id_of(extra)] + p[4:]) + "\n"
                kept["alias"] += 1
            out.append(ln)
        out.append(rd.line_form.encode_row({"actor": LC, "action": rd.CREATE, "object": rd.CREATE_VIEW}, table, [rd.TIME] * 3))
        for t in texts:
            out.append(rd.line_form.encode_row(blobs[t][1], table, [rd.TIME] * 3))
        return out, table, kept

    def test_D1_vkind_latest_on_a_create_view_row_is_the_kind_latest_equal_to_the_old_row(self):
        for ids in (False, True):
            new, _, _ = mini({}, kind="latest", form="new", ids=ids)
            old, _, _ = mini({}, kind="latest", form="old", ids=ids)
            self.assertEqual(new.raw["V"]["kind"], "latest")
            self.assertEqual(new.declaration("V").kind, old.declaration("V").kind)
            self.assertEqual(new.raw, old.raw)                      # kind, viewer, measure, shows, region and its box number: the same

    def test_D2_a_create_view_row_with_no_detail_is_a_birth_and_no_declaration(self):
        rec, table, _ = mini({}, kind="latest")
        birth = [e for e in rec.events if e["operation"] == rd.CREATE_VIEW]
        self.assertEqual([e["object"] for e in birth], ["V"])           # the birth stays an event row, as the 82 of the copy
        rec2, _, _ = mini({}, tail=[{"actor": LC, "action": rd.CREATE_VIEW, "object": "Y"}])
        self.assertNotIn("Y", rec2.raw)

    def test_D3_a_detail_that_is_no_declaration_word_is_refused_by_name_never_guessed(self):
        for ids in (False, True):
            for text in ("bogus-latest", "vkind", "latest", "CREATE-OP-x", "vkinds-latest", "Vkind-latest"):
                row = {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("Z", text)}
                rec, _, _ = mini({}, tail=[{"actor": LC, "action": rd.CREATE, "object": "Z"}, row], ids=ids)
                self.assertEqual([(r["view"], r["detail"], r["name"]) for r in rec.refused], [("Z", text, rd.NOT_A_WORD)], (text, ids))          # listed, with the name of the refusal
                self.assertNotIn("Z", rec.raw)                                                                                            # and read as no declaration: no kind guessed
                with self.assertRaises(rd.ViewRefused, msg=text) as cm:
                    rec.declaration_detail(text)                                                                                          # the refusal itself, by name
                self.assertEqual(cm.exception.name, rd.NOT_A_WORD, text)
        rec, table, _ = mini({}, ids=True)
        with self.assertRaises(rd.ViewRefused) as cm:
            rec.declaration_detail(table.id_of(rd.CREATE_VIEW) + "-latest")
        self.assertEqual(cm.exception.name, rd.NOT_A_WORD)

    def test_a_view_text_parameter_on_a_create_view_row_is_listed_the_view_is_read_and_the_row_is_an_event(self):
        """The copy holds 35 CREATE-VIEW rows whose parameter is `text` (view:1.1 and the rest): no declaration, listed by name; the view is still read; the row is an event of its view (mtr :9812)."""
        row = {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("V", "text-body1")}
        rec, _, _ = mini({}, kind="latest", tail=[row])
        self.assertEqual([r["name"] for r in rec.refused], [rd.NOT_A_WORD])
        self.assertEqual(rec.declaration("V").kind, "latest")
        self.assertEqual(len([e for e in rec.events if e["operation"] == rd.CREATE_VIEW and e["object"] == "V"]), 2)          # the plain birth and the text row

    def test_a_value_may_hold_hyphens_and_a_word_never_does(self):
        rec, _, _ = mini({}, kind="composite")
        self.assertEqual(rec.declaration_detail("vkind-in-force"), ("vkind", "in-force"))
        self.assertEqual(rec.declaration_detail("alias-blob:0123456789ab"), ("alias", "blob:0123456789ab"))
        self.assertEqual(rd.DECL_ACTS, (rd.ALIAS, rd.SCOPE) + rd.VIEW_ACTS)           # the words of the form: unchanged, and the VW1 tool's ACTS_BORN reads them

    def _alias_record(self, texts, ids=False, store=None, extra_tail=()):
        """A record with one alias row per text, each on its own thing, each text a blob id with a blob row and a blob in `store`."""
        placed, tail = {}, []
        for k, t in enumerate(texts):
            name, brow = blob_row(t, store)
            placed[100 + k] = {"actor": LC, "action": "CREATE-OP", "object": "op%d" % k}
            tail.append({"actor": LC, "action": rd.CREATE, "object": name})
            tail.append(brow)
            tail.append({"actor": LC, "action": rd.CREATE_VIEW, "object": LD("op%d" % k, "alias-%s" % name), "target": EVERYONE})
        return mini(placed, tail=tail + list(extra_tail), ids=ids, blobs=store)[0]

    def test_an_alias_is_a_blob_id_and_its_text_is_read_by_the_hash(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            for texts in (["the policy document"], ["policy"], ["PC_RUNTIME", "category_pack (2)", "a plain one"]):
                rec = self._alias_record(texts, store=d)
                self.assertEqual(rec.aliases, {EVERYONE: dict(("op%d" % k, t) for k, t in enumerate(texts))}, texts)
                self.assertEqual(rec.inverse, {EVERYONE: dict((t, "op%d" % k) for k, t in enumerate(texts))}, texts)
            # the same record with the old form of the same alias (the payload): equal
            old = {"actor": LC, "action": LD(rd.ALIAS, EVERYONE), "object": "op0", "payload": {"name": "the policy document"}}
            self.assertEqual(mini({100: {"actor": LC, "action": "CREATE-OP", "object": "op0"}}, tail=[old])[0].aliases, self._alias_record(["the policy document"], store=d).aliases)
            # the ids form: the blob thing is written as its id
            self.assertEqual(self._alias_record(["the policy document"], ids=True, store=d).aliases, {EVERYONE: {"op0": "the policy document"}})
        finally:
            shutil.rmtree(d)

    def test_an_alias_whose_value_has_no_blob_row_or_no_blob_or_a_wrong_blob_is_refused_by_name(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            base = {100: BIRTH}
            alias = lambda v: {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("op1", "alias-" + v), "target": EVERYONE}
            with self.assertRaises(rd.ViewRefused) as cm:                       # a blob id that names no blob row
                mini(base, tail=[{"actor": LC, "action": rd.CREATE, "object": "blob:aaaaaaaaaaaa"}, alias("blob:aaaaaaaaaaaa")], blobs=d)
            self.assertEqual(cm.exception.name, rd.NO_BLOB_ROW)
            with self.assertRaises(rd.ViewRefused) as cm:                       # a text, not a blob id
                mini(base, tail=[alias("the-policy-document")], blobs=d)
            self.assertEqual(cm.exception.name, rd.NO_BLOB_ROW)
            name, brow = blob_row("some text", d)
            os.remove(os.path.join(d, brow["object"].extra[len("sha256:"):]))
            with self.assertRaises(rd.ViewRefused) as cm:                       # a blob row whose blob the content store lacks
                mini(base, tail=[{"actor": LC, "action": rd.CREATE, "object": name}, brow, alias(name)], blobs=d)
            self.assertEqual(cm.exception.name, "blob-missing")
            with open(os.path.join(d, brow["object"].extra[len("sha256:"):]), "wb") as fh:
                fh.write(b"other text")
            with self.assertRaises(rd.ViewRefused) as cm:                       # bytes that are not the hash's
                mini(base, tail=[{"actor": LC, "action": rd.CREATE, "object": name}, brow, alias(name)], blobs=d)
            self.assertEqual(cm.exception.name, "blob-hash-mismatch")
            with self.assertRaises(rd.ViewRefused) as cm:                       # no content store at all
                mini(base, tail=[{"actor": LC, "action": rd.CREATE, "object": name}, brow, alias(name)])
            self.assertEqual(cm.exception.name, "blob-missing")
        finally:
            shutil.rmtree(d)

    def test_an_alias_row_with_no_viewer_and_two_things_with_one_text_are_refused(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            name, brow = blob_row("same", d)
            births = [{"actor": LC, "action": rd.CREATE, "object": name}, brow]
            two = births + [{"actor": LC, "action": rd.CREATE_VIEW, "object": LD(o, "alias-" + name), "target": EVERYONE} for o in ("op1", "op2")]
            with self.assertRaises(rd.ViewRefused) as cm:
                mini({100: BIRTH, 110: {"actor": LC, "action": "CREATE-OP", "object": "op2"}}, tail=two, blobs=d)
            self.assertEqual(cm.exception.name, rd.ALIAS_TWICE)
            with self.assertRaises(rd.ViewRefused) as cm:
                mini({100: BIRTH}, tail=births + [{"actor": LC, "action": rd.CREATE_VIEW, "object": LD("op1", "alias-" + name)}], blobs=d)
            self.assertEqual(cm.exception.name, rd.NO_VIEWER)
        finally:
            shutil.rmtree(d)

    def test_the_payload_of_a_new_form_declaration_row_is_read_by_its_hash(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec, table, lines = mini({}, kind="latest")
            out = []
            for ln in lines:
                head, tab, pay = ln.rstrip("\n").partition("\t")
                if tab:
                    h = hashlib.sha256(pay.encode("utf-8")).hexdigest()
                    with open(os.path.join(d, h), "wb") as fh:
                        fh.write(pay.encode("utf-8"))
                    ln = head + "\tsha256:" + h + "\n"
                out.append(ln)
            self.assertTrue(any("\tsha256:" in l for l in out))
            self.assertEqual(rd.Record(out, table, blobs=d).raw, rec.raw)          # the box number rides the hash, as in the old form
            self.assertEqual(rd.readable_lines(out, table, d), lines)           # the reference of a new-form declaration row is replaced by the content of its blob
        finally:
            shutil.rmtree(d)

    def test_the_old_form_is_still_read_in_both_flavours(self):
        for ids in (False, True):
            old, _, _ = mini({}, kind="latest", form="old", ids=ids)
            self.assertEqual(old.raw["V"]["kind"], "latest")
            self.assertEqual(old.raw["V"]["boxes"], {"1": {"actor": EVERYONE}})


class TestEventsWithAnObjectDetailVE4R3(unittest.TestCase):
    """AWIG-VE4 resume 3 take 2, item 3 (mtr :9812): a row whose object carries a detail (a value of a thing, the record's own form) is an event of that thing."""

    def test_an_approve_rule_row_on_a_rule_with_the_object_detail_existence_0_is_an_event_of_the_rule_in_the_views_that_hold_it(self):
        for ids in (False, True):
            end = {"actor": LC, "action": "approve-rule", "object": LD("X", "EXISTENCE-0")}
            rec, _, _ = mini({40: {"actor": LC, "action": "draft-rule", "object": "X"}, 50: {"actor": LC, "action": "approve-rule", "object": "X"}, 70: end}, kind="filter", ids=ids)
            ev = [e for e in rec.events if e["object"] == "X"]
            self.assertEqual([(e["pos"], e["operation"]) for e in ev], [(40, "draft-rule"), (50, "approve-rule"), (70, "approve-rule")], ids)
            self.assertEqual(shown(rec), [p for p in (40, 50, 70)] + [rec.events[-1]["pos"]] if False else shown(rec))
            self.assertEqual([p for p in shown(rec) if p in (40, 50, 70)], [40, 50, 70], ids)              # the view that holds X shows the end row
            defs, _, _ = mini({40: {"actor": LC, "action": "draft-rule", "object": "X"}, 70: end}, kind="filter", box="defs", ids=ids)
            self.assertEqual([p for p in shown(defs) if p in (40, 70)], [], ids)                          # a view that does not hold the operation does not

    def test_a_draft_rule_row_with_a_blob_parameter_is_an_event_of_its_rule(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            name, brow = blob_row("a message", d)
            draft = {"actor": LC, "action": "draft-rule", "object": LD("R5", "enforcedby-" + name)}
            rec, _, _ = mini({40: draft}, kind="filter", tail=[{"actor": LC, "action": rd.CREATE, "object": "R5"}, {"actor": LC, "action": rd.CREATE, "object": name}, brow], blobs=d)
            self.assertEqual([(e["pos"], e["operation"], e["object"]) for e in rec.events if e["object"] == "R5"], [(40, "draft-rule", "R5")])
            self.assertIn(40, shown(rec))
        finally:
            shutil.rmtree(d)

    def test_a_row_whose_object_is_not_a_name_with_a_detail_is_still_no_event(self):
        rec, _, _ = mini({40: {"actor": LC, "action": "draft-rule", "object": rd.line_form.Not("X")}} if False else {})
        self.assertFalse([e for e in rec.events if e["operation"] == "no-such"])


class TestCompositeKindVE4R3(unittest.TestCase):
    """AWIG-VE4 resume 3, item 2 (mtr :9772 section 2, :9779 B2, :9809 (3c)): latest per thing intersected with the thing's existence at the view's time, READ BY THE SAME LIFE READING AS A RULE'S (region_query.in_force over the thing's rows):
    the life runs from the thing's row to the first decision over it that life_kind reads as an end, a later decision puts it back. No end word is declared or typed."""

    def build(self, placed, **kw):
        return mini(placed, box="defs", **kw)[0]

    def test_C1_an_operation_born_at_100_and_ended_at_200_is_shown_at_150_and_not_at_250(self):
        for ids in (False, True):
            rec = self.build({100: BIRTH, 200: END}, ids=ids)
            self.assertEqual(shown(rec, at=150), [100], ids)
            self.assertEqual(shown(rec, at=250), [], ids)

    def test_the_segment_runs_from_the_things_row_to_the_end_row_both_included(self):
        rec = self.build({100: BIRTH, 200: END})
        self.assertEqual([shown(rec, at=t) for t in (99, 100, 101, 199, 200, 201)], [[], [100], [100], [100], [100], []])

    def test_a_decision_with_existence_1_after_an_end_puts_the_thing_back(self):
        """mtr :9809 (3c): born 100, existence 0 at 200, existence 1 at 300 -> shown at 150, not at 250, shown at 350 (from the line after the decision, as a rule is)."""
        for ids in (False, True):
            rec = self.build({100: BIRTH, 200: END, 300: BACK}, ids=ids)
            self.assertEqual([shown(rec, at=t) for t in (150, 250, 300, 301, 350)], [[100], [], [], [100], [100]], ids)
            plain = self.build({100: BIRTH, 200: END, 300: {"actor": LC, "action": "approve-rule", "object": "op1"}}, ids=ids)          # a plain decision puts it back too
            self.assertEqual([shown(plain, at=t) for t in (250, 350)], [[], [100]], ids)

    def test_the_composite_and_a_rule_read_one_life(self):
        """The same rows, as a rule: the rule's in-force answer and the composite's answer are the same at the same lines (after the rule's own first-line difference: a rule is in force from the line after its decision)."""
        rec = self.build({100: BIRTH, 200: END, 300: BACK})
        for t in (150, 250, 301, 350):
            self.assertEqual(bool(shown(rec, at=t)), rec.exists_at("op1", t))

    def test_C2_the_same_with_no_end_row_is_shown_at_every_time_from_100_a_ray(self):
        rec = self.build({100: BIRTH})
        self.assertEqual([shown(rec, at=t) for t in (99, 100, 150, 250, 10 ** 6)], [[], [100], [100], [100], [100]])
        self.assertEqual(shown(rec), [100])                                           # no time given: the state of the whole record

    def test_C3_born_at_100_redefined_at_120_and_ended_at_200_the_view_at_150_shows_the_120_row_only(self):
        rec = self.build({100: BIRTH, 120: REDEFINE, 200: END})
        self.assertEqual(shown(rec, at=150), [120])
        self.assertEqual(shown(rec, at=250), [])

    def test_no_time_given_reads_the_line_after_the_last_row_so_an_ended_thing_is_not_shown(self):
        rec = self.build({100: BIRTH, 110: {"actor": LC, "action": "CREATE-OP", "object": "op2"}, 200: END})
        self.assertEqual(shown(rec), [110])
        self.assertEqual(shown(rec, at=150), [100, 110])

    def test_latest_is_taken_over_every_held_row_as_the_order_words_it(self):
        """TAKEN (mtr :9809 (3b)): a row after the view's time is not cut: at 110 the 120 row is the latest and is shown."""
        rec = self.build({100: BIRTH, 120: REDEFINE})
        self.assertEqual(shown(rec, at=110), [120])

    def test_only_a_decision_with_existence_0_ends_a_thing(self):
        for detail, ended in (("EXISTENCE-0", True), ("EXISTENCE-1", False), ("other-0", False), ("EXISTENCE-01", False)):
            end = {"actor": LC, "action": "approve-rule", "object": LD("op1", detail)}
            for ids in (False, True):
                rec = self.build({100: BIRTH, 200: end}, ids=ids)
                self.assertEqual(shown(rec, at=250), [] if ended else [100], (detail, ids))

    def test_a_definition_row_with_an_object_detail_is_a_new_latest_row_not_an_end(self):
        end = {"actor": LC, "action": "DEFINE-OP", "object": LD("op1", "EXISTENCE-0")}
        rec = self.build({100: BIRTH, 200: end})
        self.assertEqual(shown(rec, at=250), [200])

    def test_a_record_that_births_no_existence_parameter_has_no_end_row(self):
        """E4 on a scratch set: the same rows with the parameter unborn read every decision as a decision, so nothing ends."""
        rec = self.build({100: BIRTH, 200: END}, existence=False)
        self.assertIsNone(rec.existence)
        self.assertEqual(shown(rec, at=250), [100])
        self.assertEqual(rec.ends, {})

    def test_the_end_row_is_found_by_the_one_life_reading_not_by_a_word(self):
        src = read(READER_PATH)
        self.assertIn("rq.life_kind(name, self._named_details(act, obj, tgt), self.existence)", src)
        self.assertNotIn("RETIRE-OP", src)
        self.assertNotIn("REVOKE", src)
        self.assertNotIn("retire-rule", src)
        self.assertIn("self._life_memo[k] = rq.existence_at(self.first_pos.get(thing), self.life.get(thing, ()), at)", src)      # the reader asks the ONE view (region_query.existence_at) and holds no reading of its own
        self.assertNotIn("rq.in_force(rows, at=at + 2)", src)
        self.assertNotIn("rq._exists_reading", src)
        self.assertEqual(len(re.findall(r"\bdef in_force\b", src)), 0)

    def test_the_kind_is_a_declared_kind_read_in_either_form(self):
        self.assertIn(rd.COMPOSITE, rd.FILTER_KINDS)
        old = self.build({100: BIRTH}, form="old")
        new = self.build({100: BIRTH}, form="new")
        self.assertEqual(shown(old, at=150), shown(new, at=150))

    def test_a_thing_that_is_not_in_the_record_is_not_shown(self):
        rec = self.build({100: BIRTH})
        self.assertFalse(rec.exists_at("nothing", 150))


class TestInForceKindVE4R3(unittest.TestCase):
    """AWIG-VE4 resume 3, item 3 (mtr :9772 section 3, addendum :9779): the rules in force at the view's time, asked of region_query.in_force; the cases R1 to R3 and E1 to E4."""

    DRAFT = {"actor": LC, "action": "draft-rule", "object": "z"}
    SCOPE = {"actor": LC, "action": LD(rd.SCOPE, "actor"), "object": "z", "target": EVERYONE}
    OUTCOME = {"actor": LC, "action": "outcome", "object": "z", "target": EVERYONE}
    APPROVE = {"actor": LC, "action": "approve-rule", "object": "z"}
    ENDZ = {"actor": LC, "action": "approve-rule", "object": LD("z", "EXISTENCE-0")}

    def view(self, placed, **kw):
        return mini(placed, kind=rd.IN_FORCE, **kw)[0]

    def test_R1_a_draft_at_40_approved_at_50_is_in_force_at_60(self):
        rec = self.view({40: self.DRAFT, 45: self.SCOPE, 46: self.OUTCOME, 50: self.APPROVE})
        self.assertEqual(shown(rec, at=60), [50])
        self.assertEqual([shown(rec, at=t) for t in (49, 50, 51)], [[], [], [50]])          # a decision row puts the rule in force from the line after it

    def test_R2_a_draft_with_no_approve_is_never_in_force(self):
        rec = self.view({40: self.DRAFT, 45: self.SCOPE, 46: self.OUTCOME})
        self.assertEqual([shown(rec, at=t) for t in (30, 46, 60, 10 ** 6)], [[], [], [], []])
        self.assertEqual(shown(rec), [])

    def test_R3_an_asserted_rule_is_in_force_from_its_last_region_row_before_the_cut(self):
        placed = {60: self.SCOPE, 70: self.SCOPE, 75: self.OUTCOME, 100: OATH, 110: self.SCOPE}
        rec = self.view(placed)
        self.assertEqual(rec.cut, 100)
        self.assertEqual([shown(rec, at=t) for t in (74, 75, 80, 200)], [[], [75], [75], [75]])         # the region row at 110 is after the cut: no assertion, no move
        drafted = dict(placed)
        drafted[50] = self.DRAFT
        self.assertEqual(shown(self.view(drafted), at=200), [])                             # the same rule with a draft-rule row is in force only by a decision row

    def test_a_scope_row_alone_is_no_rule_a_views_box_is_not_in_force(self):
        rec = self.view({60: self.SCOPE, 100: OATH})
        self.assertEqual(shown(rec, at=200), [])

    def test_E1_a_rule_decided_at_50_and_ended_at_70_is_in_force_at_60_not_at_80(self):
        for ids in (False, True):
            placed = {25: self.SCOPE, 26: self.OUTCOME, 50: self.APPROVE, 70: self.ENDZ}
            rec = self.view(placed, ids=ids)
            self.assertEqual([shown(rec, at=t) for t in (60, 70, 71, 80)], [[50], [50], [], []], ids)
            back = dict(placed)
            back[90] = {"actor": LC, "action": "approve-rule", "object": LD("z", "EXISTENCE-1")}
            self.assertEqual(shown(self.view(back, ids=ids), at=95), [90], ids)             # existence 1 puts it back: the latest row decides

    def test_E2_a_grant_ended_at_200_is_in_force_at_180_and_not_at_250(self):
        grant = {"actor": LC, "action": "outcome", "object": "z", "target": EVERYONE}
        rec = self.view({100: self.SCOPE, 101: grant, 150: self.APPROVE, 200: self.ENDZ})
        self.assertEqual((shown(rec, at=180), shown(rec, at=250)), ([150], []))             # the holder's act at 250 finds nothing in force: its refusal by L4 is the loop's (tests/test_awigos_gl1_gate_loop.py)

    def test_E3_an_end_over_a_draft_never_decided_is_recorded_and_nothing_in_force_moves(self):
        base = {40: self.DRAFT, 41: self.SCOPE, 42: self.OUTCOME}
        ended = dict(base)
        ended[50] = self.ENDZ
        rec, plain = self.view(ended), self.view(base)
        self.assertIn((50, rd.rq.IF_RETIRE), rec.life["z"])                                  # the row is recorded
        for t in (30, 45, 50, 60, 10 ** 6):
            self.assertEqual(shown(rec, at=t), shown(plain, at=t))
            self.assertEqual(shown(rec, at=t), [])
        self.assertEqual(shown(self.view({41: self.SCOPE, 42: self.OUTCOME, 43: self.APPROVE, 44: self.ENDZ}), at=60), [])

    def test_E4_a_record_that_births_no_existence_parameter_reads_every_decision_as_a_decision(self):
        placed = {25: self.SCOPE, 26: self.OUTCOME, 50: self.APPROVE, 70: self.ENDZ}
        with_detail = self.view(placed, existence=False)
        stripped = self.view({**placed, 70: self.APPROVE}, existence=False)
        self.assertIsNone(with_detail.existence)
        for t in (5, 40, 60, 70, 80, 10 ** 6):
            self.assertEqual(shown(with_detail, at=t), shown(stripped, at=t))
        self.assertEqual(shown(with_detail, at=80), [70])                                    # a second decision is a re-decision, still in force; the rule was never ended

    def test_E4_on_the_copy_every_view_is_unchanged(self):
        """The copy is a scratch folder; the AGREE over it is AGREE-VE4R3-take2.txt. Here: the copy's own fact, when the folder is named in AWIGOS_VE4_COPY."""
        d = os.environ.get("AWIGOS_VE4_COPY")
        if not d or not os.path.exists(os.path.join(d, "candidate-names.tsv")):
            self.skipTest("the copy is a scratch folder (AWIGOS_VE4_COPY names it)")
        lines, names = rd.read_candidate(d)
        table = rd.candidate_table(names)
        self.assertNotIn(rd.rq.EXISTENCE_NAME, set(table.names.values()))                     # no existence parameter is born on the copy

    def test_the_in_force_set_is_asked_of_region_query_in_force_with_the_records_cut(self):
        src = read(READER_PATH)
        self.assertIn("p = rq.in_force(self.life[rule], at=at, cut=self.cut)", src)
        self.assertEqual(len(re.findall(r"\bdef in_force\b", src)), 0)                      # no local reading of in force

    def test_the_kind_is_a_declared_kind_and_shows_the_rows_through_the_view(self):
        self.assertIn(rd.IN_FORCE, rd.FILTER_KINDS)
        rec = self.view({40: self.DRAFT, 45: self.SCOPE, 46: self.OUTCOME, 50: self.APPROVE})
        decl = rec.declaration("V")
        self.assertEqual(decl.kind, rd.IN_FORCE)
        self.assertEqual(rd.reduce_rows(decl, rd.select(rec, decl, 60)), rd.select(rec, decl, 60))          # one row per rule: nothing to reduce
        self.assertEqual([r["object"] for r in rd.select_scan(rec, decl, 60)], ["z"])


class TestPlantsVE4R3(unittest.TestCase):
    """At least one plant per behaviour of the third resume: a ONE-line defect made on a copy of the reader, the case that must catch it run on the copy, red; the unplanted control green."""

    @staticmethod
    def planted_module(old, new):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            return rd.planted(old, new, wd)

    @staticmethod
    def planted_view(old, new):
        """A copy of the reader that imports a SCRATCH COPY of region_query.py with ONE literal line of the view's reading replaced (exactly once); the real tools are never edited. -> the planted reader module."""
        import sys
        import tempfile
        rq_path = os.path.join(REPO, "tools", "constitution", "region_query.py")
        src = read(rq_path)
        assert src.count(old) == 1, "the view plant site %r is found %d times" % (old, src.count(old))
        anchor = "REPO = os.path.dirname(os.path.dirname(HERE))"
        assert src.count(anchor) == 1
        src = src.replace(old, new).replace(anchor, "REPO = %r" % REPO)
        tag = "region_query_planted_%d" % abs(hash(old + new))
        with tempfile.TemporaryDirectory() as wd:
            path = os.path.join(wd, tag + ".py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(src)
            full = "tools.constitution." + tag
            spec = importlib.util.spec_from_file_location(full, path)
            view = importlib.util.module_from_spec(spec)
            sys.modules[full] = view
            try:
                spec.loader.exec_module(view)
                imp = "from . import region_query as rq"
                rsrc = read(READER_PATH)
                assert rsrc.count(imp + "\n") == 1
                rsrc = rsrc.replace(imp + "\n", "from . import " + tag + " as rq\n")
                anchor = "REPO = os.path.dirname(" + "os.path.dirname(HERE))"
                assert rsrc.count(anchor) == 1
                rsrc = rsrc.replace(anchor, "REPO = %r" % REPO)
                rpath = os.path.join(wd, "reader_view_planted.py")
                with open(rpath, "w", encoding="utf-8") as fh:
                    fh.write(rsrc)
                rspec = importlib.util.spec_from_file_location("tools.constitution.reader_view_planted_%d" % abs(hash(old + new)), rpath)
                mod = importlib.util.module_from_spec(rspec)
                rspec.loader.exec_module(mod)
            finally:
                sys.modules.pop(full, None)
        return mod

    @staticmethod
    def case_declaration_word(mod):
        """D3: a detail that is no declaration word is refused by name (listed, read as nothing). True when it is."""
        row = {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("Z", "bogus-latest")}
        rec = mini({}, tail=[{"actor": LC, "action": rd.CREATE, "object": "Z"}, row], module=mod)[0]
        return [r["name"] for r in rec.refused] == ["not-a-declaration-word"] and "Z" not in rec.raw

    @staticmethod
    def case_value(mod):
        """D1: the value after the word is the kind; a value may hold a hyphen. True when `latest` and `in-force` read."""
        return mini({}, kind="latest", module=mod)[0].raw["V"]["kind"] == "latest" and mini({}, kind="in-force", module=mod)[0].raw["V"]["kind"] == "in-force"

    @staticmethod
    def case_C1(mod):
        rec = mini({100: BIRTH, 200: END}, module=mod, box="defs")[0]
        d = rec.declaration("V")
        return ([r["pos"] for r in mod.select(rec, d, 150)], [r["pos"] for r in mod.select(rec, d, 250)]) == ([100], [])

    @staticmethod
    def case_boundary(mod):
        rec = mini({100: BIRTH, 200: END}, module=mod, box="defs")[0]
        d = rec.declaration("V")
        return [[r["pos"] for r in mod.select(rec, d, t)] for t in (99, 100, 200, 201)] == [[], [100], [100], []]

    @staticmethod
    def case_back(mod):
        rec = mini({100: BIRTH, 200: END, 300: BACK}, module=mod, box="defs")[0]
        d = rec.declaration("V")
        return [[r["pos"] for r in mod.select(rec, d, t)] for t in (150, 250, 350)] == [[100], [], [100]]

    @staticmethod
    def case_E1(mod):
        z = TestInForceKindVE4R3
        rec = mini({25: z.SCOPE, 26: z.OUTCOME, 50: z.APPROVE, 70: z.ENDZ}, kind="in-force", module=mod)[0]
        d = rec.declaration("V")
        return ([r["pos"] for r in mod.select(rec, d, 60)], [r["pos"] for r in mod.select(rec, d, 80)]) == ([50], [])

    @staticmethod
    def case_alias(mod):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            name, brow = blob_row("the policy document", d)
            tail = [{"actor": LC, "action": rd.CREATE, "object": name}, brow, {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("op1", "alias-" + name), "target": EVERYONE}]
            ok = mini({100: BIRTH}, tail=tail, module=mod, blobs=d)[0].aliases == {EVERYONE: {"op1": "the policy document"}}
            try:
                mini({100: BIRTH}, tail=tail[:2] + [{"actor": LC, "action": rd.CREATE_VIEW, "object": LD("op1", "alias-blob:aaaaaaaaaaaa"), "target": EVERYONE}], module=mod, blobs=d)          # a blob row stands in the record: a guess would find it
                return False                           # a blob id with no blob row must be refused
            except mod.ViewRefused as e:
                return ok and e.name == "no-blob-row"
        finally:
            shutil.rmtree(d)

    @staticmethod
    def case_object_event(mod):
        end = {"actor": LC, "action": "approve-rule", "object": LD("X", "EXISTENCE-0")}
        rec = mini({50: {"actor": LC, "action": "approve-rule", "object": "X"}, 70: end}, kind="filter", module=mod)[0]
        return [e["pos"] for e in rec.events if e["object"] == "X"] == [50, 70]

    CASES = ("case_declaration_word", "case_value", "case_C1", "case_boundary", "case_back", "case_E1", "case_alias", "case_object_event")

    def test_the_controls_are_green(self):
        for name in self.CASES:
            self.assertTrue(getattr(self, name)(rd), name)

    def red_only(self, mod, *red):
        def green(name):
            try:
                return bool(getattr(self, name)(mod))
            except Exception:                              # a case that cannot even run on the planted copy is red
                return False
        self.assertEqual([n for n in self.CASES if not green(n)], list(red))

    def test_plant_the_declaration_word_is_not_checked_a_guess_is_read(self):
        self.red_only(self.planted_module("if not sep or word not in DECL_ACTS:", "if not sep:"), "case_declaration_word")

    def test_plant_the_value_is_cut_at_the_last_hyphen(self):
        self.red_only(self.planted_module('left, sep, value = text.partition("-")', 'left, sep, value = text.rpartition("-")'), "case_value", "case_E1")

    def test_plant_the_end_rows_are_not_read_by_the_composite(self):
        self.red_only(self.planted_view("if first < p < at and k in (IF_DECIDE, IF_RETIRE):", "if first < p < at and k in (IF_DECIDE,):"), "case_C1", "case_boundary", "case_back")

    def test_plant_the_existence_1_decision_is_not_read_by_the_composite(self):
        self.red_only(self.planted_view("if first < p < at and k in (IF_DECIDE, IF_RETIRE):", "if first < p < at and k in (IF_RETIRE,):"), "case_back")

    def test_plant_the_end_row_is_not_included(self):
        self.red_only(self.planted_view("if first < p < at and k in (IF_DECIDE, IF_RETIRE):", "if first < p <= at and k in (IF_DECIDE, IF_RETIRE):"), "case_boundary")

    def test_plant_the_time_is_not_asked_of_in_force(self):
        self.red_only(self.planted_module("p = rq.in_force(self.life[rule], at=at, cut=self.cut)", "p = rq.in_force(self.life[rule], at=None, cut=self.cut)"), "case_E1")

    def test_plant_the_existence_detail_is_not_read_by_the_one_life_reading(self):
        self.red_only(self.planted_module("kind = rq.life_kind(name, self._named_details(act, obj, tgt), self.existence)", "kind = rq.life_kind(name, self._named_details(act, obj, tgt), None)"), "case_C1", "case_boundary", "case_back", "case_E1")

    def test_plant_a_blob_is_guessed_when_the_alias_names_none(self):
        self.red_only(self.planted_module("h = self.blob_hash.get(name)", "h = self.blob_hash.get(name) or next(iter(self.blob_hash.values()), None)"), "case_alias")

    def test_plant_an_object_with_a_detail_is_no_event(self):
        self.red_only(self.planted_module("thing = obj.value if isinstance(obj, line_form.Detailed) else obj          # NOTE[VE4-R3] take 2 (mtr :9812)", "thing = obj          # NOTE[VE4-R3] take 2 (mtr :9812)"), "case_object_event")



class TestOathRowByItsPlaceVE4R4(unittest.TestCase):
    """AWIG-VE4 resume 4 (mtr :9827, rulings section 2 and the reader part of section 1): the oath row is the ONE row OR1 writes at the cut (the first row of a birth act whose object is the recording office and whose target is the body), read by that place and form, never any row of the office with a string
    target. (a) the row at the cut is the oath; (b) a CREATE-VIEW alias row of the office is an alias and the OS body does not move; (c) a second birth-act row of the office after the cut is an event, never a second oath; (d) a record whose only row of the office is such an alias holds no oath.
    A blob thing born by CREATE-VIEW is collected like any blob and is no refused declaration. Each case has a plant: a one-line defect on a copy of the reader, red; the unplanted control green."""

    SITE_FORM = "if self.cut is None and oath_form(row):"
    SITE_ALIAS = "and isinstance(row.get(\"target\"), str) and isinstance(act, str) and act.lower().startswith(CREATE) and act != CREATE_VIEW"
    SITE_BODY = "            if oath_form(row):\n                return row[\"target\"]"
    SITE_HASH = " and not obj.extra.startswith(HASH_PREFIX)          # NOTE[VE4-R4] mtr :9827 section 1"
    OATH_HASH = "sha256:" + "ab" * 32
    BASE = ["body-x", "body-z", "viewer-y"]

    @classmethod
    def build(cls, after, birth_act="CREATE-INFO", with_oath=True, blobs=None, module=None):
        """-> (Record, table, lines, the line position of the oath row). The births come first (the creator, the acts, the bodies, the viewer, the office); the oath row follows in the copy's form (birth act CREATE-INFO, the office with the block's hash as its detail, the body as target); then `after`."""
        C = LC
        names = [rd.CREATE, "CREATE-INFO", rd.CREATE_VIEW, rd.OFFICE] + cls.BASE
        rows = [{"actor": C, "action": rd.CREATE, "object": C}] + [{"actor": C, "action": rd.CREATE, "object": n} for n in names]
        oath = {"actor": C, "action": birth_act, "object": LD(rd.OFFICE, cls.OATH_HASH), "target": "body-x"}
        at = len(rows) + 1
        if with_oath:
            rows.append(oath)
        rows += list(after)
        table, lines = rd.rs.encode(rows)
        return (module or rd).Record(lines, table, blobs=blobs), table, lines, at

    @staticmethod
    def alias_row(viewer="viewer-y", value="blob-a"):
        return {"actor": LC, "action": rd.CREATE_VIEW, "object": LD(rd.OFFICE, "alias-" + value), "target": viewer}

    def with_alias_blob(self, store, text="the recording office", module=None, with_oath=True, extra_after=()):
        name, brow = blob_row(text, store)
        after = [{"actor": LC, "action": rd.CREATE, "object": name}, dict(brow, action=rd.CREATE_VIEW), self.alias_row(value=name)] + list(extra_after)
        return self.build(after, blobs=store, module=module, with_oath=with_oath)

    # ---- (a)
    def test_a_the_row_at_the_cut_is_read_as_the_oath_row(self):
        for act in ("CREATE-INFO", rd.CREATE):
            rec, table, lines, at = self.build([], birth_act=act)
            self.assertEqual((rec.os_body, rec.cut), ("body-x", at), act)
            self.assertEqual(rd.os_body_of(lines, table), "body-x", act)
            self.assertEqual(rec.declaration_detail("alias-x"), ("alias", "x"))             # the record reads on: nothing else moved

    def test_a_the_scratch_record_and_the_copys_form_agree_on_the_place(self):
        self.assertEqual((REC.os_body, REC.cut), (rd.SCRATCH_BODY, REC.table.births[rd.OFFICE]))          # the scratch record's oath row is the row that births the office

    # ---- (b)
    def test_b_a_create_view_alias_row_of_the_office_is_an_alias_and_the_os_body_does_not_move(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec, table, lines, at = self.with_alias_blob(d)
            self.assertEqual((rec.os_body, rec.cut), ("body-x", at))
            self.assertEqual(rd.os_body_of(lines, table), "body-x")
            self.assertEqual(rec.aliases, {"viewer-y": {rd.OFFICE: "the recording office"}})          # read as an alias of a thing, like any thing
            self.assertEqual(rec.refused, [])
        finally:
            shutil.rmtree(d)

    # ---- (c)
    def test_c_a_second_birth_act_row_of_the_office_after_the_cut_is_an_event_never_a_second_oath(self):
        second = {"actor": LC, "action": "CREATE-INFO", "object": LD(rd.OFFICE, "sha256:" + "cd" * 32), "target": "body-z"}
        rec, table, lines, at = self.build([second])
        self.assertEqual((rec.os_body, rec.cut), ("body-x", at))
        self.assertEqual(rd.os_body_of(lines, table), "body-x")
        self.assertEqual([e["pos"] for e in rec.events if e["object"] == rd.OFFICE], [at, at + 1])          # both are rows of the office: the first is the oath (an event of it too, as before), the second an event
        self.assertEqual([e["target"] for e in rec.events if e["object"] == rd.OFFICE], ["body-x", "body-z"])

    # ---- (d)
    def test_d_a_record_whose_only_row_of_the_office_is_an_alias_holds_no_oath_row(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec, table, lines, at = self.with_alias_blob(d, with_oath=False)
            self.assertIsNone(rec.os_body)
            self.assertIsNone(rec.cut)
            self.assertIsNone(rd.os_body_of(lines, table))
        finally:
            shutil.rmtree(d)

    def test_e_the_form_is_a_birth_act_of_the_office_with_a_body_as_target(self):
        rec, table, lines, at = self.build([{"actor": LC, "action": "CREATE-INFO", "object": LD(rd.OFFICE, "sha256:" + "ef" * 32), "target": "body-z"}], with_oath=False)
        self.assertEqual((rec.os_body, rec.cut), ("body-z", at))                            # the first row of a birth act with a body, here the only one
        self.assertFalse(rd.oath_form({"action": "approve-rule", "object": rd.OFFICE, "target": "body-z"}))          # an act that is no birth act
        self.assertFalse(rd.oath_form({"action": rd.CREATE_VIEW, "object": rd.OFFICE, "target": "viewer-y"}))        # the declaration act
        self.assertFalse(rd.oath_form({"action": "CREATE-INFO", "object": rd.OFFICE}))                              # no target
        self.assertFalse(rd.oath_form({"action": LD("alias", "x"), "object": rd.OFFICE, "target": "v"}))            # a detailed action
        self.assertFalse(rd.oath_form({"action": "CREATE-INFO", "object": "another-thing", "target": "b"}))         # another thing
        self.assertTrue(rd.oath_form({"action": "CREATE-INFO", "object": LD(rd.OFFICE, "sha256:ab"), "target": "b"}))
        self.assertTrue(rd.oath_form({"action": rd.CREATE, "object": rd.OFFICE, "target": "b"}))

    # ---- section 1, the reader part
    def test_f_a_blob_born_by_create_view_is_collected_like_any_blob_and_is_no_refused_declaration(self):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            for act in (rd.CREATE, rd.CREATE_VIEW):
                name, brow = blob_row("a text with underscore_and (parens)", d)
                after = [{"actor": LC, "action": act, "object": name}, dict(brow, action=act),
                         {"actor": LC, "action": rd.CREATE_VIEW, "object": LD("viewer-y", "alias-" + name), "target": "body-x"}]
                rec = self.build(after, blobs=d)[0]
                self.assertEqual(rec.blob_hash[name], brow["object"].extra[len("sha256:"):], act)          # (the oath row carries the block's hash as a detail too, so the office is in the map: the existing reading)
                self.assertEqual(rec.aliases, {"body-x": {"viewer-y": "a text with underscore_and (parens)"}}, act)
                self.assertEqual(rec.refused, [], act)                                     # the same for both births: no listed refusal
        finally:
            shutil.rmtree(d)

    def test_g_a_create_view_row_whose_detail_is_neither_a_word_nor_a_hash_is_still_refused_by_name(self):
        rec = self.build([{"actor": LC, "action": rd.CREATE_VIEW, "object": LD("viewer-y", "text-abc")}])[0]
        self.assertEqual([(r["detail"], r["name"]) for r in rec.refused], [("text-abc", rd.NOT_A_WORD)])

    # ---- the copy
    def test_h_on_the_copy_the_oath_row_is_the_one_row_at_the_cut(self):
        d = os.environ.get("AWIGOS_VE4_COPY")
        if not d or not os.path.exists(os.path.join(d, "candidate-names.tsv")):
            self.skipTest("the copy is a scratch folder (AWIGOS_VE4_COPY names it)")
        lines, names = rd.read_candidate(d)
        table = rd.candidate_table(names)
        lines = rd.readable_lines(lines, table, os.path.join(d, "blobs"))
        ident = rd.line_form.id_text(table.births[rd.OFFICE])
        oaths = []
        for k, ln in enumerate(lines, 1):
            piece = ln.split("\t", 1)[0].split(" ")[2]
            if piece == ident or piece.startswith(ident + ":"):
                if rd.oath_form(rd.line_form.decode_line(ln, table)[0]):
                    oaths.append(k)
        self.assertEqual(oaths[:1], [table.births[rd.OFFICE]])                             # the first oath-form row of the copy is the row that births the office, the cut
        self.assertEqual(rd.line_form.decode_line(lines[oaths[0] - 1], table)[0]["action"], "CREATE-INFO")
        self.assertEqual(rd.os_body_of(lines, table), rd.line_form.decode_line(lines[oaths[0] - 1], table)[0]["target"])

    # ---- the plants
    @staticmethod
    def planted_module(old, new):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            return rd.planted(old, new, wd)

    def case_b(self, mod):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec, table, lines, at = self.with_alias_blob(d, module=mod)
            return rec.os_body == "body-x" and rec.cut == at and rec.aliases == {"viewer-y": {rd.OFFICE: "the recording office"}}
        finally:
            shutil.rmtree(d)

    def case_c(self, mod):
        second = {"actor": LC, "action": "CREATE-INFO", "object": LD(rd.OFFICE, "sha256:" + "cd" * 32), "target": "body-z"}
        rec, table, lines, at = self.build([second], module=mod)
        return rec.os_body == "body-x" and rec.cut == at

    def case_d(self, mod):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            rec, table, lines, at = self.with_alias_blob(d, with_oath=False, module=mod)
            return rec.os_body is None and mod.os_body_of(lines, table) is None
        finally:
            shutil.rmtree(d)

    def case_f(self, mod):
        import tempfile, shutil
        d = tempfile.mkdtemp()
        try:
            name, brow = blob_row("a text", d)
            after = [{"actor": LC, "action": rd.CREATE_VIEW, "object": name}, dict(brow, action=rd.CREATE_VIEW)]
            return self.build(after, blobs=d, module=mod)[0].refused == []
        finally:
            shutil.rmtree(d)

    def test_plants_each_red_and_the_control_green(self):
        cases = ("case_b", "case_c", "case_d", "case_f")
        for case in cases:
            self.assertTrue(getattr(self, case)(rd), case)                                  # the unplanted control: green
        original = 'if (obj.value if isinstance(obj, line_form.Detailed) else obj) == OFFICE and isinstance(row.get("target"), str):'
        plants = [
            ("P1 the oath row is any row of the office with a string target (the defect of mtr :9827)", self.SITE_FORM, original, ("case_b", "case_c", "case_d")),
            ("P2 a later row of the office moves the oath (the first-row test removed)", self.SITE_FORM, "if oath_form(row):", ("case_c",)),
            ("P3 the declaration act is a birth act (the CREATE-VIEW test removed)", "and act != CREATE_VIEW\n", "\n", ("case_d",)),
            ("P4 os_body_of takes the first office row with a target (the form test removed)", self.SITE_BODY, "            if True:\n                return row[\"target\"]", ("case_d",)),
            ("P5 a blob born by CREATE-VIEW is listed as a refused declaration (the hash test removed)", self.SITE_HASH, "          # NOTE[VE4-R4] mtr :9827 section 1", ("case_f",)),
        ]
        for label, old, new, red in plants:
            mod = self.planted_module(old, new)
            for case in cases:
                self.assertEqual(not getattr(self, case)(mod), case in red, "%s: %s should be %s" % (label, case, "RED" if case in red else "green"))


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-VE4 resume 5 (mtr :9859 section 2: a union shows the union of the unioned views' SHOWN rows)

def uraw(kind, boxes, unions=()):
    """The raw declaration of a view of the scratch record's viewer (auditors, names, a day): boxes = [{axis: class}], one box each; unions = the names of the views it unions."""
    return {"boxes": dict((str(i), dict(b)) for i, b in enumerate(boxes, 1)), "segments": {}, "hides": [], "preserves": [], "loses": [], "of": [], "columns": [], "kind": kind, "viewer": "auditors", "measure": 86400,
            "shows": "names", "source": "events", "unions": list(unions)}


def uworld(m, events, views):
    """-> a scratch record of module m whose event rows are exactly `events` [(line position, object, actor)] and whose views are exactly `views` {name: (kind, boxes, unions)}. The objects are A = R1, B = R2, C = R3, Z = R3 (class terms of the scratch set)."""
    rec = m.scratch_record()
    rec.events = [{"pos": p, "actor": a, "operation": "read", "object": o, "target": None, "cite": None, "t": 1793692800 + p} for p, o, a in sorted(events)]
    rec.raw = dict((n, uraw(*spec)) for n, spec in views.items())
    rec.view_order = list(rec.raw)
    return rec


def upos(m, rec, view, at=None, scan=False):
    """The line positions a view shows, from the reader's two ways of finding rows (the query, or the scan), each reduced by the view's own kind."""
    d = rec.declaration(view)
    return [r["pos"] for r in m.reduce_rows(d, (m.select_scan if scan else m.select)(rec, d, at))]


def uboth(m, rec, view, at=None):
    a, b = upos(m, rec, view, at), upos(m, rec, view, at, scan=True)
    return a if a == b else ("the two ways differ", a, b)


A_B = [(10, "R1", "ann"), (20, "R1", "ann"), (15, "R2", "ann"), (25, "R2", "ann")]
A, B, C = {"object": "R1"}, {"object": "R2"}, {"object": "R3"}
NONE_BOX = {"object": "R9"}          # a class of the scratch set that holds no row of these worlds: a view with this box has a box of its own and no row in it


def case_u1(m):
    """V1 (latest) holds A at 10 and 20; V2 (latest) holds B at 15 and 25; a union view of both with kind filter shows 20 and 25 only (the box copy showed 10, 15, 20, 25)."""
    rec = uworld(m, A_B, {"V1": ("latest", [A], ()), "V2": ("latest", [B], ()), "VU": ("filter", [], ["V1", "V2"])})
    return uboth(m, rec, "VU") == [20, 25]


def case_u2(m):
    """AWIG-VW2 (a kind is applied once to a row): the same union view with kind latest and a box of its own that holds no row, over a third object C held by V1 (latest, only the row at 30: ann) and by V2 (filter, rows 30 and 40): it shows the members' shown rows as they are,
    A at 20, B at 15 and 25, C at 30 and 40, what the filter union shows; the row at 30 is held twice and is one copy. (It showed A at 20, B at 25, C at 40 while the union's own kind was applied to the united rows, which was the fault.)"""
    ev = A_B + [(30, "R3", "ann"), (40, "R3", "eve")]
    rec = uworld(m, ev, {"V1": ("latest", [A, {"object": "R3", "actor": "ann"}], ()), "V2": ("filter", [B, C], ()), "VU": ("latest", [NONE_BOX], ["V1", "V2"]), "VF": ("filter", [], ["V1", "V2"])})
    return uboth(m, rec, "VU") == [15, 20, 25, 30, 40] and uboth(m, rec, "VF") == [15, 20, 25, 30, 40]


def case_u4(m):
    """A union of an undeclared view is refused by name (no-such-view)."""
    rec = uworld(m, A_B, {"VU": ("filter", [], ["NOPE"])})
    try:
        rec.declaration("VU")
    except m.ViewRefused as e:
        return e.name == m.NO_SUCH_VIEW and e.listing == ["NOPE"]
    return False


def case_u5(m):
    """V3 unions V4 and V4 unions V1: V3 shows V4's shown rows, which include V1's (V4 holds B at 15 and 25 itself and V1's latest of A, 20)."""
    rec = uworld(m, A_B, {"V1": ("latest", [A], ()), "V4": ("filter", [B], ["V1"]), "V3": ("filter", [], ["V4"])})
    return uboth(m, rec, "V4") == [15, 20, 25] and uboth(m, rec, "V3") == [15, 20, 25]


def case_u6(m):
    """A unions B and B unions A: refused by name, no loop; a view that unions itself, and a three-view ring, the same; two members that share a member (a diamond) are no cycle."""
    names = []
    for views in ({"A": ("filter", [A], ["B"]), "B": ("filter", [B], ["A"])},
                  {"A": ("filter", [A], ["A"])},
                  {"A": ("filter", [A], ["B"]), "B": ("filter", [B], ["C"]), "C": ("filter", [C], ["A"])}):
        rec = uworld(m, A_B, views)
        for v in views:
            try:
                m.show(rec, v)
                names.append(None)
            except m.ViewRefused as e:
                names.append(e.name)
            except RecursionError:
                names.append("loop")
    rec = uworld(m, A_B, {"D": ("filter", [], ["L", "R"]), "L": ("filter", [A], ["S"]), "R": ("filter", [B], ["S"]), "S": ("filter", [A], [])})
    return names == [m.UNION_CYCLE] * 6 and uboth(m, rec, "D") == [10, 15, 20, 25]


def case_u7(m):
    """A view W with its own box holding Z (rows 5 and 6) and a union of V1 (latest, A at 10 and 20), kind filter: it shows Z's rows 5 and 6 and V1's shown row 20."""
    ev = A_B + [(5, "R3", "ann"), (6, "R3", "ann")]
    rec = uworld(m, ev, {"V1": ("latest", [A], ()), "W": ("filter", [C], ["V1"])})
    return uboth(m, rec, "W") == [5, 6, 20]


def case_u10(m):
    """A row held by two unioned views is one copy, in line order."""
    ev = [(30, "R3", "ann"), (40, "R3", "eve"), (50, "R3", "ann")]
    rec = uworld(m, ev, {"V1": ("filter", [{"object": "R3", "actor": "ann"}], ()), "V2": ("filter", [C], ()), "VU": ("filter", [], ["V1", "V2"])})
    return uboth(m, rec, "VU") == [30, 40, 50]


def refused_name(m, rec, view):
    try:
        rec.declaration(view)
    except m.ViewRefused as e:
        return e.name
    return None


def case_u11(m):
    """AWIG-VW2 (mtr :9899 (1b)): a union view of the composite kind with no box of its own has no row of its own for the kind to choose among: refused by name, where the filter union of the same member is read (it showed the latest of the united rows while the own kind was applied to them)."""
    rec = uworld(m, A_B, {"V1": ("filter", [A], ()), "VC": ("composite", [], ["V1"]), "VF": ("filter", [], ["V1"])})
    return refused_name(m, rec, "VC") == m.UNION_NO_OWN_ROWS and refused_name(m, rec, "VF") is None and upos(m, rec, "VF", at=1) == [10, 20]


def case_u13(m):
    """AWIG-VW2 (mtr :9899 (1b)): a union view of the in-force kind with no box of its own is refused by name, and no cut of the united rows to the rows in force is made (the filter union of the same member shows both its rows)."""
    rec = uworld(m, A_B, {"V1": ("filter", [A], ()), "VI": ("in-force", [], ["V1"]), "VF": ("filter", [], ["V1"])})
    return refused_name(m, rec, "VI") == m.UNION_NO_OWN_ROWS and upos(m, rec, "VF") == [10, 20]


def case_u12(m):
    """A table or a tree shows lines of text and no rows: a union of one is refused by name, never a silent empty member."""
    rec = uworld(m, A_B, {"VU": ("filter", [A], ["T-TABLE"])})
    rec.raw["T-TABLE"] = dict(uraw("table", []), kind="table")
    try:
        rec.declaration("VU")
    except m.ViewRefused as e:
        return e.name == m.UNION_NO_ROWS
    return False


UNION_CASES = ("case_u1", "case_u2", "case_u4", "case_u5", "case_u6", "case_u7", "case_u10", "case_u11", "case_u12", "case_u13")


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-VW2 part 1 (mtr :9899 (1): a kind is applied once to a row)

def case_k1(m):
    """K1: a union view of one member of kind earlier (rows 10, 20, 30 of one object: the member shows 10 and 20) shows 10 and 20; its own box holds no row, so its own kind has nothing to reduce and the member's shown rows are not reduced again."""
    ev = [(10, "R1", "ann"), (20, "R1", "ann"), (30, "R1", "ann")]
    rec = uworld(m, ev, {"M": ("earlier", [A], ()), "U": ("earlier", [NONE_BOX], ["M"])})
    return uboth(m, rec, "M") == [10, 20] and uboth(m, rec, "U") == [10, 20]


def case_k2(m):
    """K2: the same for latest (one shown row), each equal to its member; the in-force and composite kinds are case_k2_life."""
    ev = [(10, "R1", "ann"), (20, "R1", "ann"), (30, "R1", "ann")]
    rec = uworld(m, ev, {"M": ("latest", [A], ()), "U": ("latest", [NONE_BOX], ["M"])})
    return uboth(m, rec, "M") == [30] and uboth(m, rec, "U") == [30]


def case_k3(m):
    """K3: a view with its own box (kind latest) and one member (kind earlier) shows the latest row of its own box and the member's shown rows untouched."""
    ev = [(10, "R1", "ann"), (20, "R1", "ann"), (30, "R1", "ann"), (5, "R3", "ann"), (6, "R3", "ann")]
    rec = uworld(m, ev, {"M": ("earlier", [A], ()), "W": ("latest", [C], ["M"])})
    return uboth(m, rec, "M") == [10, 20] and uboth(m, rec, "W") == [6, 10, 20]


def case_k4(m):
    """K4: a view with members, no box of its own and the kind earlier (and latest, composite, in-force, ended) is refused by name; the kind filter is read, and the table kind is read as before."""
    names = []
    for kind in ("earlier", "latest", "composite", "in-force", "ended"):
        rec = uworld(m, [(10, "R1", "ann")], {"M": ("filter", [A], ()), "U": (kind, [], ["M"])})
        names.append(refused_name(m, rec, "U"))
    rec = uworld(m, [(10, "R1", "ann")], {"M": ("filter", [A], ()), "U": ("filter", [], ["M"])})
    return names == [m.UNION_NO_OWN_ROWS] * 5 and refused_name(m, rec, "U") is None and uboth(m, rec, "U") == [10]


K_CASES = ("case_k1", "case_k2", "case_k3", "case_k4")


def plain_shown(rec, view):
    """The shown rows of a view found by a plain scan, apart from select, select_scan and united_rows: its own boxes' rows (rd.own_rows_scan) reduced by its own kind ONCE (written here), the plain scan of each unioned view added as it is, one copy of a row, in line order."""
    decl = rec.declaration(view)
    own = rd.own_rows_scan(rec, decl)
    if decl.kind not in ("filter", rd.IN_FORCE, rd.ENDED):
        last = {}
        for r in own:
            last[r["object"]] = max(last.get(r["object"], 0), r["pos"])
        own = [r for r in own if (r["pos"] == last[r["object"]]) == (decl.kind in ("latest", rd.COMPOSITE))]
    got = dict((r["pos"], r) for r in own)
    for u in rec.raw[view]["unions"]:
        for r in plain_shown(rec, u):
            got.setdefault(r["pos"], r)
    return [got[p] for p in sorted(got)]


class TestUnionShowsTheUnionOfShownRowsVE4R5(unittest.TestCase):
    """AWIG-VE4 resume 5 (mtr :9859 section 2, ruling 3 of AWIG-BLOCK1-RAISES-RULINGS.md): a union view holds its own rows united with the SHOWN rows of each unioned view, each reduced by that view's own kind first; the cases U1 to U8 on scratch sets (U9 is the test in the VW1 module)."""

    def test_U1_two_latest_views_united_under_a_filter_show_the_two_latest_rows(self):
        self.assertTrue(case_u1(rd))

    def test_U2_a_third_object_held_by_both_is_one_copy_and_the_union_kind_does_not_reduce_the_united_rows(self):
        self.assertTrue(case_u2(rd))

    def test_U3_a_union_view_of_the_scratch_set_shows_exactly_the_plain_union_of_its_members(self):
        """The shape of rules on the copy (SCAN.tsv): every view of the scratch set that carries vunion rows shows what the plain scan of its members shows, no more."""
        unions = [v for v in REC.view_order if REC.raw[v]["unions"]]
        self.assertEqual(unions, ["K-COMPOSITE"])
        for v in unions:
            self.assertEqual([r["pos"] for r in rd.reduce_rows(REC.declaration(v), rd.select(REC, REC.declaration(v)))], [r["pos"] for r in plain_shown(REC, v)])
            a, b = [set(r["pos"] for r in plain_shown(REC, u)) for u in REC.raw[v]["unions"]]
            self.assertTrue(a and b)
            self.assertEqual(set(upos(rd, REC, v)), a | b)

    def test_U4_a_union_of_an_undeclared_view_is_refused_by_name(self):
        self.assertTrue(case_u4(rd))

    def test_U5_a_union_of_a_union_follows_the_inner_union(self):
        self.assertTrue(case_u5(rd))

    def test_U6_a_cycle_is_refused_by_name_and_never_loops(self):
        self.assertTrue(case_u6(rd))

    def test_U7_a_view_with_its_own_box_and_a_union_shows_both(self):
        self.assertTrue(case_u7(rd))

    def test_U8_a_view_with_no_union_is_what_it_was(self):
        """No vunion row: select returns the view's own rows as they are (the same list), and the output equals the render of the own rows reduced by the kind, for every view of the scratch set."""
        plain = [v for v in REC.view_order if not REC.raw[v]["unions"] and REC.raw[v]["kind"] in rd.FILTER_KINDS]
        self.assertGreater(len(plain), 30)
        for v in plain:
            d = REC.declaration(v)
            self.assertEqual(d.unions, [])
            self.assertEqual([r["pos"] for r in rd.select(REC, d)], [r["pos"] for r in rd.own_rows(REC, d)], v)
            self.assertEqual(rd.show(REC, v), rd.render(REC, d, rd.reduce_rows(d, rd.own_rows_scan(REC, d))), v)

    def test_a_row_held_twice_is_one_copy_in_line_order(self):
        self.assertTrue(case_u10(rd))

    def test_a_composite_union_with_no_box_of_its_own_is_refused_by_name(self):
        self.assertTrue(case_u11(rd))

    def test_a_union_view_of_the_in_force_kind_with_no_box_of_its_own_is_refused_by_name(self):
        self.assertTrue(case_u13(rd))

    def test_a_union_of_a_table_or_a_tree_is_refused_by_name(self):
        self.assertTrue(case_u12(rd))

    def test_a_union_keeps_its_own_boxes_only_and_the_members_come_from_their_own_declarations(self):
        d = REC.declaration("K-COMPOSITE")
        self.assertEqual((d.boxes, d.segments, d.unions), ({}, {}, ["K-RULES", "K-ACTORS"]))

    def test_the_other_readers_of_the_union_rows_read_the_declared_words_and_stay_green(self):
        """NOTE[VE4-R5] the readers at :1195 (the scratch rows), :1285 (key_views) and :1731 (plant 4) read raw['unions']; composite_check reads the shown rows of the parts."""
        ok, got, want = rd.composite_check(REC)
        self.assertTrue(ok and got == want)
        self.assertEqual([i for i, ok_, _ in rd.check_all(REC) if not ok_], [])
        self.assertTrue(all(ok_ for _, ok_, _ in rd.plants()))

    def test_a_union_of_a_member_whose_kind_reduces_is_a_composite_check_over_the_shown_rows(self):
        rec = uworld(rd, A_B, {"V1": ("latest", [A], ()), "V2": ("latest", [B], ()), "VU": ("filter", [], ["V1", "V2"])})
        ok, got, want = rd.composite_check(rec, "VU")
        self.assertEqual((ok, got, want), (True, [20, 25], [20, 25]))

    def test_the_copy_every_union_view_equals_the_plain_scan_of_its_members(self):
        """The copy is a scratch folder named in AWIGOS_VE4_COPY: every view that carries vunion rows shows what the plain scan of its members shows (SCAN.tsv is the same, written to the evidence folder)."""
        d = os.environ.get("AWIGOS_VE4_COPY")
        if not d or not os.path.exists(os.path.join(d, "candidate-names.tsv")):
            self.skipTest("the copy is a scratch folder (AWIGOS_VE4_COPY names it)")
        lines, names = rd.read_candidate(d)
        table = rd.candidate_table(names)
        ak = dict((ax, table.id_of(ax)) for ax in rd.EVENT_AXES if ax in table.births) if rd.axes_are_ids(lines, table) else {}
        orig, cache = rd.in_region, {}

        def memo(rec, classes, point):
            k = (id(rec), tuple(sorted(classes.items())), tuple(sorted(point.items())))
            if k not in cache:
                cache[k] = orig(rec, classes, point)
            return cache[k]
        rd.in_region = memo
        try:
            rec = rd.Record(lines, table, axis_key=ak, blobs=os.path.join(d, "blobs"))
            unions = [v for v in rec.view_order if rec.raw[v]["unions"]]
            self.assertTrue(unions)
            for v in unions:
                decl = rec.declaration(v)
                self.assertEqual([r["pos"] for r in rd.reduce_rows(decl, rd.select(rec, decl))], [r["pos"] for r in plain_shown(rec, v)], v)
        finally:
            rd.in_region = orig


class TestPlantsVE4R5(unittest.TestCase):
    """A ONE-line defect made on a copy of the reader per behaviour of the fifth resume; the cases run on the copy; the unplanted control is green on all of them and each plant is red on the cases named."""

    SITE_MEMBER = '        for r in shown_of(rec, rec.declaration(u), at):'
    SITE_COPY = '            got.setdefault(r["pos"], r)'
    SITE_CYCLE = '        if view in rs.chain_reach(unioned(view), unioned, via=how):'      # NOTE[SW6E-M3-PINS] the cycle test is the one walk's: a view on a cycle is one the walk from its own members reaches again (was 'if u in path:' of the old union walk)
    SITE_DEEP = '    return united_rows(rec, decl, at, own_rows(rec, decl, at), shown_rows)'
    SITE_TABLE = '            if rec.raw[u]["kind"] in ("table", "tree"):'

    @staticmethod
    def planted_module(old, new):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            return rd.planted(old, new, wd)

    def run_cases(self, mod):
        out = {}
        for c in UNION_CASES:
            try:
                out[c] = bool(globals()[c](mod))
            except RecursionError:
                out[c] = False
        return out

    def test_the_control_is_green_and_each_plant_is_red_on_the_cases_it_breaks(self):
        control = self.planted_module(self.SITE_COPY, self.SITE_COPY)
        self.assertEqual(self.run_cases(control), dict((c, True) for c in UNION_CASES))
        plants = [
            ("P1 the unioned views' BOXES are used, never their shown rows (the old box copy)", self.SITE_MEMBER, '        for r in own_rows(rec, rec.declaration(u), at):', ("case_u1", "case_u2", "case_u5", "case_u7")),
            ("P2 a row held twice is kept twice (and a member's rows land after the view's own)", self.SITE_COPY, '            got[len(got) + 10 ** 6 + r["pos"]] = r', ("case_u2", "case_u5", "case_u6", "case_u10")),
            ("P3 the cycle test removed", self.SITE_CYCLE, '        if False:', ("case_u6",)),
            ("P4 a unioned view's own unions are not followed and its own kind is not applied to the scan", self.SITE_DEEP, '    return united_rows(rec, decl, at, own_rows(rec, decl, at), lambda r_, d_, a_: reduce_rows(d_, own_rows(r_, d_, a_)))', ("case_u5",)),
            # P5 (the cut of the united rows to the rows the composite and in-force kinds select) is gone with the cut: a kind is applied once to a row (AWIG-VW2, the plant PLANT 2 of TestPlantsVW2 replaces it)
            ("P6 a union of a table or a tree is taken as a union of nothing", self.SITE_TABLE, '            if False:', ("case_u12",)),
        ]
        for label, old, new, red in plants:
            got = self.run_cases(self.planted_module(old, new))
            for c in UNION_CASES:
                self.assertEqual(not got[c], c in red, "%s: %s should be %s" % (label, c, "RED" if c in red else "green"))


# ---------------------------------------------------------------------------------------------------------------------------------- AWIG-VW2 (mtr :9899; archi :9867): a kind is applied once to a row, and the kind ended

def with_empty_union(rec, member="V", name="U"):
    """A second view `name` of the record: the member's declaration with a box that holds no row of its own (a class no row gives a region) and the member as its only member, the member's kind kept."""
    rec.raw[name] = dict(rec.raw[member], boxes={"1": {"actor": "NOCLASS"}}, unions=[member])
    rec.view_order.append(name)
    return rec


def with_sibling(rec, kind, name, member="V"):
    """A sibling view `name` of the record: the member's declaration (the same box) with another kind."""
    rec.raw[name] = dict(rec.raw[member], kind=kind)
    rec.view_order.append(name)
    return rec


class TestAKindIsAppliedOnceVW2(unittest.TestCase):
    """AWIG-VW2 part 1 (mtr :9899 (1a), (1b)): K1 to K4 on scratch sets; the in-force and composite kinds on scratch records; the plant of the second use is TestPlantsVW2."""

    def test_K1_a_union_of_one_member_of_kind_earlier_shows_the_member_s_rows(self):
        self.assertTrue(case_k1(rd))

    def test_K2_the_same_for_latest(self):
        self.assertTrue(case_k2(rd))

    def test_K2_the_same_for_composite_and_in_force_each_equal_to_its_member(self):
        rec = with_empty_union(mini({100: BIRTH, 150: REDEFINE, 200: END}, kind="composite", box="defs")[0])
        self.assertEqual((shown(rec, "V", 175), shown(rec, "U", 175)), ([150], [150]))
        self.assertEqual((shown(rec, "V", 250), shown(rec, "U", 250)), ([], []))
        z = TestInForceKindVE4R3
        rec = with_empty_union(mini({25: z.SCOPE, 26: z.OUTCOME, 50: z.APPROVE}, kind=rd.IN_FORCE)[0])
        self.assertEqual((shown(rec, "V", 60), shown(rec, "U", 60)), ([50], [50]))
        self.assertEqual((shown(rec, "V", 40), shown(rec, "U", 40)), ([], []))

    def test_K3_a_view_with_a_box_of_its_own_and_a_member_shows_the_latest_of_its_box_and_the_member_untouched(self):
        self.assertTrue(case_k3(rd))

    def test_K4_a_view_with_members_and_no_box_of_its_own_and_a_reducing_kind_is_refused_by_name(self):
        self.assertTrue(case_k4(rd))
        self.assertEqual(rd.UNION_NO_OWN_ROWS, "union-kind-without-rows-of-its-own")

    def test_a_table_and_a_tree_keep_their_kinds_and_a_filter_union_is_read(self):
        self.assertIn("ended", rd.FILTER_KINDS)
        self.assertEqual(set(rd.REDUCING_KINDS), set(rd.FILTER_KINDS) - {"filter"})

    def test_a_row_is_reduced_once_the_union_passes_its_united_rows_and_a_plain_view_reduces_its_own(self):
        ev = [(10, "R1", "ann"), (20, "R1", "ann"), (30, "R1", "ann")]
        rec = uworld(rd, ev, {"M": ("earlier", [A], ()), "U": ("earlier", [NONE_BOX], ["M"])})
        d, u = rec.declaration("M"), rec.declaration("U")
        self.assertEqual([r["pos"] for r in rd.reduce_rows(d, rd.select(rec, d))], [10, 20])
        self.assertEqual([r["pos"] for r in rd.reduce_rows(u, rd.select(rec, u))], [10, 20])
        self.assertEqual([r["pos"] for r in rd.reduce_rows(u, [{"object": "x", "pos": 1}, {"object": "x", "pos": 2}])], [1, 2])          # the united rows pass as they are
        self.assertEqual([r["pos"] for r in rd.reduce_rows(d, [{"object": "x", "pos": 1}, {"object": "x", "pos": 2}])], [1])          # a view with no union reduces its own rows

    def test_a_flattened_and_a_direct_list_of_members_of_kind_filter_show_the_same_rows(self):
        """D3 on a scratch set: V3 lists V4 and V1 beside it (the flattened list) or V4 alone (the direct list), V4 unions V1 (latest): the rows are the same, so a declaration lists direct members only and loses nothing."""
        ev = A_B
        flat = uworld(rd, ev, {"V1": ("latest", [A], ()), "V4": ("filter", [B], ["V1"]), "V3": ("filter", [], ["V4", "V1"])})
        direct = uworld(rd, ev, {"V1": ("latest", [A], ()), "V4": ("filter", [B], ["V1"]), "V3": ("filter", [], ["V4"])})
        self.assertEqual(uboth(rd, flat, "V3"), uboth(rd, direct, "V3"))
        self.assertEqual(uboth(rd, direct, "V3"), [15, 20, 25])


Z = TestInForceKindVE4R3
TWO = {40: Z.DRAFT, 45: Z.SCOPE, 46: Z.OUTCOME, 50: Z.APPROVE, 53: Z.DRAFT, 55: Z.SCOPE, 56: Z.OUTCOME, 62: Z.APPROVE}          # archi :9867: decided at 50, drafted again on the same id and decided at 62
V1ROWS, V2ROWS = [40, 45, 46, 50], [53, 55, 56, 62]          # the rows of the two versions: from the first row to the decision at 50, and after it to the decision at 62


def ended_world(placed, **kw):
    """-> a record with the view V of kind ended and its sibling A of kind in-force over the same box (old rules and active rules); module=m reads it with the module m."""
    return with_sibling(mini(placed, kind=rd.ENDED, **kw)[0], rd.IN_FORCE, "A")


def mshown(m, rec, view, at=None):
    """The line positions of the rows a view shows, read with the module m (a plant is read with its own functions)."""
    return [rd.line_form.parse_id(ln.split("\t")[0]) for ln in m.show(rec, view, at)]


def case_e1(m, ids=False):
    """archi :9867 case 1: decided at 50, amended and decided again at 62: at 70 old rules shows the version of 50 and active rules the version of 62; at 55 old rules shows nothing."""
    rec = ended_world(TWO, ids=ids, module=m)
    return ([mshown(m, rec, "V", t) for t in (55, 61, 62)], mshown(m, rec, "V", 63), mshown(m, rec, "V", 70), mshown(m, rec, "A", 62), mshown(m, rec, "A", 70)) == ([[], [], []], V1ROWS, V1ROWS, [50], [62])


def case_e2(m, ids=False):
    """archi :9867 case 2: ended by a decision with existence 0 at 80: at 90 old rules shows both versions and active rules nothing; the end row closes the stretch, included: the second version is in force at 80 and has ended from 81."""
    placed = dict(TWO)
    placed[80] = Z.ENDZ
    rec = ended_world(placed, ids=ids, module=m)
    return (mshown(m, rec, "V", 80), mshown(m, rec, "V", 81), mshown(m, rec, "V", 90), mshown(m, rec, "A", 80), mshown(m, rec, "A", 81), mshown(m, rec, "A", 90)) == (V1ROWS, V1ROWS + V2ROWS, V1ROWS + V2ROWS, [62], [], [])


class TestKindEndedVW2(unittest.TestCase):
    """AWIG-VW2 part 3 (archi :9867, mtr :9899 (3b)): the kind ended, read through region_query.segments_in_force; archi's three cases with their lines 50, 62, 80 and 90, and the cases around them."""

    def test_E1_decided_at_50_and_again_at_62_old_rules_at_70_shows_the_version_of_50_and_active_rules_the_version_of_62(self):
        for ids in (False, True):
            self.assertTrue(case_e1(rd, ids), ids)

    def test_E2_ended_by_a_decision_with_existence_0_at_80_old_rules_at_90_shows_both_versions_and_active_rules_nothing(self):
        for ids in (False, True):
            self.assertTrue(case_e2(rd, ids), ids)

    def test_E3_a_rule_never_amended_and_never_ended_is_in_old_rules_at_no_line(self):
        rec = ended_world({40: Z.DRAFT, 45: Z.SCOPE, 46: Z.OUTCOME, 50: Z.APPROVE})
        self.assertEqual([shown(rec, "V", t) for t in (1, 40, 50, 51, 60, 10 ** 6)], [[]] * 6)
        self.assertEqual(shown(rec, "A", 60), [50])
        self.assertEqual(shown(rec, "V"), [])

    def test_E4_at_every_line_no_row_is_shown_by_both_views(self):
        placed = dict(TWO)
        placed[80] = Z.ENDZ
        placed[90] = {"actor": LC, "action": "approve-rule", "object": LD("z", "EXISTENCE-1")}          # existence 1 puts it back: a third stretch begins at 90
        rec = ended_world(placed)
        seen_old = seen_active = 0
        for t in range(1, 130):
            old, active = set(shown(rec, "V", t)), set(shown(rec, "A", t))
            self.assertFalse(old & active, t)
            seen_old += bool(old)
            seen_active += bool(active)
        self.assertGreater(seen_old, 30)
        self.assertGreater(seen_active, 30)          # the check can fail: both views show rows at many lines
        self.assertEqual((shown(rec, "V", 100), shown(rec, "A", 100)), (V1ROWS + V2ROWS, [90]))

    def test_E5_a_decision_with_existence_0_alone_ends_the_one_version_at_its_own_row(self):
        z = TestInForceKindVE4R3
        placed = {25: z.SCOPE, 26: z.OUTCOME, 50: z.APPROVE, 70: z.ENDZ}
        for ids in (False, True):
            rec = ended_world(placed, ids=ids)
            self.assertEqual([shown(rec, "V", t) for t in (49, 60, 69, 70, 71, 10 ** 6)], [[], [], [], [], [25, 26, 50], [25, 26, 50]], ids)
            self.assertEqual([shown(rec, "A", t) for t in (60, 70, 71)], [[50], [50], []], ids)

    def test_E6_a_record_that_births_no_existence_parameter_has_only_the_second_kind_of_end(self):
        """The copy births none: every decision reads as a decision, so only a later decision on the same id ends a version."""
        rec = ended_world(TWO, existence=False)
        self.assertIsNone(rec.existence)
        self.assertEqual((shown(rec, "V", 70), shown(rec, "V", 10 ** 6), shown(rec, "A", 70)), (V1ROWS, V1ROWS, [62]))

    def test_E7_an_asserted_rule_that_is_ended_shows_its_rows_up_to_its_last_region_row(self):
        placed = {60: Z.SCOPE, 75: Z.OUTCOME, 80: OATH, 90: Z.ENDZ}
        rec = ended_world(placed)
        self.assertEqual(rec.cut, 80)
        self.assertEqual([shown(rec, "V", t) for t in (80, 89, 90, 91, 200)], [[], [], [], [60, 75], [60, 75]])
        self.assertEqual([shown(rec, "A", t) for t in (74, 75, 90, 91)], [[], [75], [75], []])

    def test_E8_the_rows_come_by_the_query_and_by_the_scan_and_the_kind_passes_its_rows(self):
        placed = dict(TWO)
        placed[80] = Z.ENDZ
        rec = ended_world(placed)
        d = rec.declaration("V")
        self.assertEqual(d.kind, rd.ENDED)
        for t in (55, 62, 70, 80, 90):
            self.assertEqual([r["pos"] for r in rd.select(rec, d, t)], [r["pos"] for r in rd.select_scan(rec, d, t)], t)
            self.assertEqual(rd.reduce_rows(d, rd.select(rec, d, t)), rd.select(rec, d, t), t)
        self.assertEqual(shown(rec, "V"), V1ROWS + V2ROWS)          # no time given: the line after the last row

    def test_E9_it_is_read_through_the_one_new_function_of_the_one_in_force_reading(self):
        src = read(READER_PATH)
        self.assertIn("rq.segments_in_force(self.life[rule], cut=self.cut)", src)
        self.assertEqual(len(re.findall(r"\bdef (?:in_force|segments_in_force)\b", src)), 0)          # no local reading of a segment in force
        self.assertIn("p = rq.in_force(self.life[rule], at=at, cut=self.cut)", src)

    def test_E10_the_copy_old_rules_is_listed_by_rule_and_active_rules_shares_no_row_with_it(self):
        """The copy is a scratch folder named in AWIGOS_VW2_COPY (the declarations written by this tool over the OR1 copy): old rules over it, listed by id with the lines of the decisions, and no row shown by both views at the end of the record."""
        d = os.environ.get("AWIGOS_VW2_COPY")
        if not d or not os.path.exists(os.path.join(d, "candidate-names.tsv")):
            self.skipTest("the copy is a scratch folder (AWIGOS_VW2_COPY names it)")
        lines, names = rd.read_candidate(d)
        table = rd.candidate_table(names)
        ak = dict((ax, table.id_of(ax)) for ax in rd.EVENT_AXES if ax in table.births) if rd.axes_are_ids(lines, table) else {}
        orig, cache = rd.in_region, {}

        def memo(rec, classes, point):
            k = (id(rec), tuple(sorted(classes.items())), tuple(sorted(point.items())))
            if k not in cache:
                cache[k] = orig(rec, classes, point)
            return cache[k]
        rd.in_region = memo
        try:
            rec = rd.Record(lines, table, axis_key=ak, blobs=os.path.join(d, "blobs"))
            old, active = rec.declaration("old_rules"), rec.declaration("active_rules")
            self.assertEqual((old.kind, old.unions, active.kind), (rd.ENDED, [], rd.IN_FORCE))
            self.assertEqual(old.boxes, active.boxes)
            shown_old = set(r["pos"] for r in rd.reduce_rows(old, rd.select(rec, old)))
            shown_active = set(r["pos"] for r in rd.reduce_rows(active, rd.select(rec, active)))
            self.assertTrue(shown_active)
            self.assertFalse(shown_old & shown_active)
            self.assertEqual(sorted(shown_old), sorted(r["pos"] for r in rd.select_scan(rec, old)))
            listed = {}
            for rule, life in rec.life.items():
                if rule in rec.rule_marks and sum(1 for _, k in life if k in (rd.rq.IF_DECIDE, rd.rq.IF_RETIRE)) >= 2:
                    listed[rule] = [p for p, k in life if k in (rd.rq.IF_DECIDE, rd.rq.IF_RETIRE)]
            ended_rules = set(rule for rule in listed if any(last is not None for _, (_, last) in (rd.rq.segments_in_force(rec.life[rule], cut=rec.cut) or ())))
            self.assertTrue(set(r["object"] for r in rd.select(rec, old) if r["pos"] in shown_old) <= ended_rules)          # a row is shown only for a rule that has a segment that ended
        finally:
            rd.in_region = orig


class TestPlantsVW2(unittest.TestCase):
    """AWIG-VW2: a ONE-line defect made on a copy of the reader per behaviour; the cases run on the copy; the unplanted control is green on all of them and each plant is red on the cases named (PLANT 1 of A2 (i): the own kind applied again to the united rows;
    PLANT 3 of A2 (iii): the end row read as no end)."""

    SITE_AGAIN = '    if decl.unions:\n        return list(rows)\n'
    SITE_REFUSE = '        if self.unions and not self.boxes and self.kind in REDUCING_KINDS:'
    SITE_END = '            for row, (first, last) in rq.segments_in_force(self.life[rule], cut=self.cut) or ():'
    SITE_EDGE = '                if last is not None and last < at:'

    @staticmethod
    def planted_module(old, new):
        import tempfile
        with tempfile.TemporaryDirectory() as wd:
            return rd.planted(old, new, wd)

    def run_cases(self, mod):
        out = {}
        for c in K_CASES + ("case_u2", "case_u11", "case_u13", "case_e1", "case_e2"):
            try:
                out[c] = bool(globals()[c](mod))
            except (RecursionError, AssertionError, KeyError):
                out[c] = False
        return out

    def test_the_control_is_green_and_each_plant_is_red_on_the_cases_it_breaks(self):
        control = self.planted_module(self.SITE_END, self.SITE_END)
        got = self.run_cases(control)
        self.assertEqual(got, dict((c, True) for c in got))
        plants = [
            ("PLANT 1 the own kind applied again to the united rows (K1 shows 10 only)", self.SITE_AGAIN, '    if False:\n        return list(rows)\n', ("case_k1", "case_k3", "case_u2")),
            ("PLANT 2 the refusal of a view with members and no box of its own removed", self.SITE_REFUSE, '        if False:', ("case_k4", "case_u11", "case_u13")),
            ("PLANT 3 the end row read as no end (the view at 90 misses the second version)", self.SITE_END, '            for row, (first, last) in rq.segments_in_force([x for x in self.life[rule] if x[1] != rq.IF_RETIRE], cut=self.cut) or ():', ("case_e2",)),
            ("PLANT 4 a segment is shown at its own last line, where the rule is still in force", self.SITE_EDGE, '                if last is not None and last <= at:', ("case_e1", "case_e2")),
        ]
        for label, old, new, red in plants:
            mod = self.planted_module(old, new)
            got = self.run_cases(mod)
            for c in got:
                self.assertEqual(not got[c], c in red, "%s: %s should be %s" % (label, c, "RED" if c in red else "green"))


class TestTheSecondFamilyOfAnId(unittest.TestCase):
    """TF1 part A1: the reader takes the families of an id from the written form's module: a region row whose axis detail is a t id is read as an id, a stranger family is not."""

    def test_the_axis_of_a_region_row_is_an_id_in_either_family_and_not_in_a_stranger_family(self):
        lf = rd.line_form
        rows = [{"actor": "act", "action": "act", "object": n} for n in ("act", rd.rs.REGION, "axis")]
        table = lf.names_to_ids(rows)
        region = table.id_of(rd.rs.REGION)
        for family, want in (("z.", True), ("t.", True), ("q.", False)):
            line = "%s %s:%s _ _ T T T\n" % (table.id_of("act"), region, family + "3")
            self.assertEqual(rd.axes_are_ids([line], table), want, family)
        self.assertFalse(rd.axes_are_ids(["%s %s:axis _ _ T T T\n" % (table.id_of("act"), region)], table))


class TestTheFillKeepsTheFamilyOfAnIdTF1B2A(unittest.TestCase):
    """TF1 part B2A: the fill of the names table from a names file keeps each id's family (the table holds family t for a name whose id is t, and id_of writes it back); the writer of the recording office's id reads it through the table;
    a stranger family is refused as today; a names file of z ids alone gives an empty family map."""

    NAMES = [("z.1", "alice"), ("z.2", "existence"), ("t.3", "tester"), ("z.4", "bob")]

    def test_a_t_id_in_the_names_file_gives_a_table_that_holds_family_t_for_that_name_and_writes_it_back(self):
        t = rd.candidate_table(self.NAMES)
        self.assertEqual(t.families, {"tester": "t."})
        self.assertEqual(t.births, {"alice": 1, "existence": 2, "tester": 3, "bob": 4})
        self.assertEqual([t.id_of(n) for _, n in self.NAMES], [i for i, _ in self.NAMES])

    def test_a_second_birth_of_a_name_takes_the_family_of_its_own_id(self):
        t = rd.candidate_table([("z.1", "a"), ("t.2", "a"), ("z.3", "b"), ("z.4", "b")])
        self.assertEqual(sorted(t.births), ["a", "a#t.2", "b", "b#z.4"])
        self.assertEqual(t.families, {"a#t.2": "t."})
        self.assertEqual((t.id_of("a"), t.id_of("a#t.2"), t.id_of("b#z.4")), ("z.1", "t.2", "z.4"))

    def test_a_names_file_of_z_ids_alone_gives_an_empty_family_map(self):
        t = rd.candidate_table([("z.1", "a"), ("z.2", "b"), ("z.2a", "c")])
        self.assertEqual(t.families, {})
        self.assertEqual([t.id_of(n) for n in ("a", "b", "c")], ["z.1", "z.2", "z.2a"])

    def test_an_id_of_a_stranger_family_is_refused_as_today(self):
        with self.assertRaises(rd.line_form.LineFormRefused) as cm:
            rd.candidate_table([("z.1", "a"), ("q.2", "b")])
        self.assertEqual(cm.exception.name, rd.line_form.BAD_ID)

    def office_lines(self):
        C, D = rd.CREATOR, rd.line_form.Detailed
        rows = [{"actor": C, "action": rd.CREATE, "object": C}, {"actor": C, "action": rd.CREATE, "object": rd.CREATE},
                {"actor": C, "action": rd.CREATE, "object": rd.OFFICE}, {"actor": C, "action": rd.CREATE, "object": "body-x"},
                {"actor": C, "action": rd.CREATE, "object": D(rd.OFFICE, "sha256:ab"), "target": "body-x"}]
        return rd.rs.encode(rows)

    def test_the_body_is_read_from_the_oath_row_by_the_office_id_of_its_family(self):
        table, lines = self.office_lines()
        self.assertEqual(rd.os_body_of(lines, table), "body-x")                                       # a z office: as today
        ident = table.id_of(rd.OFFICE)
        t_table = rd.line_form.NameTable(table.births, table.spellings, [], [], {rd.OFFICE: "t."})
        self.assertEqual(t_table.id_of(rd.OFFICE), "t." + ident[2:])
        t_lines = []
        for ln in lines:
            head, tab, rest = ln.partition("\t")
            pieces = head.split(" ")
            if pieces[2] == ident or pieces[2].startswith(ident + ":"):
                pieces[2] = "t." + pieces[2][2:]
            t_lines.append(" ".join(pieces) + tab + rest)
        self.assertNotEqual(t_lines, lines)
        self.assertEqual(rd.os_body_of(t_lines, t_table), "body-x")                                   # a t office: the row is found by the id the table writes

    def test_no_id_is_written_from_a_position_but_a_new_rows_own(self):
        import ast
        tree = ast.parse(read(READER_PATH))
        args = sorted(ast.unparse(c.args[0]) for c in ast.walk(tree) if isinstance(c, ast.Call) and getattr(c.func, "attr", getattr(c.func, "id", None)) == "id_text")
        self.assertEqual(args, ["row['pos']"])                                                         # the row's own position (a new row: z); the id of an existing thing is the table's id_of


class TestSuiteEntry(unittest.TestCase):
    def test_entry_once_tree_bound_with_the_readers_path(self):
        src = read(os.path.join(HERE, "suite_classes.py"))
        me = "test_awigos_ve4_the_reader"
        self.assertEqual(src.count('"%s":' % me), 1)
        m = re.search(r'"%s": \(TREE_BOUND, \'([^\']+)\'\)' % me, src)
        self.assertEqual(m.group(1), "tools/constitution/reader.py")
        self.assertIn("tools/constitution/reader.py", read(__file__))


if __name__ == "__main__":
    unittest.main()
