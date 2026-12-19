#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library runner that runs the derive tests of the 24 foundation words and the constructions C06 to C11 one at a time and prints each with yes or no, one verdict for the chain and one line for the live tie; it reads the module and the test file and writes nothing). NON-GOAL: no offensive capability. Validate by running it. Full declaration: SCOPE-STATEMENT.md.
"""run_chain.py - THE RUNNER OF THE CHAIN (AWIG-CC2, re-tied by AWIG-CC2B): each of the 24 words and the 6 constructions with yes or no, then one verdict.

    python3 tools/foundation/run_chain.py [--tests PATH] [--words PATH]

A word or construction is yes when it has at least one derive test (a test method named test_wNN_... or test_cNN_...) and every one of them
passes; else no. The chain is yes when all 30 are yes. Only those methods run: the plant and tie tests of the test file are not run here, so
the runner never runs itself. The last line is the LIVE TIE, 'live tie: n differences', the module's count against the live design/79 and the
newest live ledger; it is information, never a failure. When the module refuses its own import (a forward call), the runner prints the refusal,
prints every row as no, and the chain is no. The runner writes nothing. Exit 0 when the chain is yes, 1 when it is no, 3 on bad arguments.

    python3 tools/foundation/run_chain.py --kinds [--tests PATH] [--words PATH]     (AWIG-RN1G) the same output, then one group line per kind row and per construction

THE KIND TESTS. The five kinds of dimension are the class rows T-K-005 to T-K-009; their derive tests are named test_kind_t_k_00N_... (never test_cNN_, so the reading
of the constructions above is unchanged). With --kinds the runner reads those tests AFTER the default output, one group per kind row (the name opens with t_k_00N, which
gives T-K-00N) and one per construction C01 to C05 (the name ends with _cNN or _cNN_under_it, which gives CNN), each test run once. A group line is 'KIND <id> yes|no',
then '    read <test> [of <kind row>]' per test, '    red <test>: <last line of its traceback>' per failure, and '    no kind test names this row' for a group with no test.
A group is yes when it has at least one test and every one passes. The plant and control tests of the file (test_kind_plant_*, test_kind_control_*) are not run. With a
refused import every group is no with no line under it. Without --kinds the output is byte-equal to what it was before this flag existed. Exit 1 when a group is no, as when the chain is.
"""
import importlib.util
import io
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DEFAULT_TESTS = os.path.join(REPO, "tests", "test_awigos_foundation_words.py")
DEFAULT_WORDS = os.path.join(REPO, "tools", "constitution", "words.py")
WORD_TEST = re.compile(r"^test_([wc])(\d\d)_")
IDS = ["W%02d" % i for i in range(1, 25)] + ["C%02d" % i for i in range(6, 12)]
KIND_TEST = re.compile(r"^test_kind_t_k_(\d{3})_")                 # a derive test of a kind row: the name opens with the kind row (t_k_005 gives T-K-005)
KIND_WRITING = re.compile(r"_c(\d\d)(?:_under_it)?$")               # and names a construction at its end (_c01_under_it, _c02 give C01, C02), or none (T-K-006, T-K-009)
KIND_IDS = ["T-K-%03d" % i for i in range(5, 10)] + ["C%02d" % i for i in range(1, 6)]


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            for sub in _flatten(item):
                yield sub
        else:
            yield item


def _first_error(tb):
    """The line of a traceback that names the error (an assertion's own difference text runs on after it, so its last line is a pointer); else the last line."""
    lines = tb.strip().splitlines()
    return next((ln for ln in lines if re.match(r"^[A-Za-z_.]*(Error|Exception)\b", ln)), lines[-1])


def kind_groups(cases):
    """cases = [(test case, kind row, construction or None)] -> {group id: [(test name, passed, [red lines])]}; each test is run ONCE and counts under its kind row and
    under the construction its name ends with."""
    groups = {kid: [] for kid in KIND_IDS}
    for case, kind_row, construction in cases:
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=0).run(unittest.TestSuite([case]))
        reds = ["%s: %s" % (t.id().split(".")[-1], _first_error(tb)) for t, tb in result.failures + result.errors]
        entry = (case._testMethodName, result.wasSuccessful(), reds, kind_row)
        for gid in (kind_row, construction):
            if gid in groups:
                groups[gid].append(entry)
    return groups


def print_kinds(groups, refused=False):
    """One line per group in KIND_IDS order; returns True when every group is yes. With a refused import every group is no and no note is printed under it."""
    ok = True
    for gid in KIND_IDS:
        entries = groups.get(gid, [])
        yes = bool(entries) and all(e[1] for e in entries)
        ok = ok and yes
        print("KIND %s %s" % (gid, "yes" if yes else "no"))
        for name, _passed, _reds, kind_row in entries:
            print("    read %s%s" % (name, "" if gid == kind_row else " of %s" % kind_row))
        for _name, _passed, reds, _kind_row in entries:
            for r in reds:
                print("    red " + r)
        if not entries and not refused:
            print("    no kind test names this row")
    return ok


def main(argv):
    tests_path, words_path = DEFAULT_TESTS, DEFAULT_WORDS
    kinds = False
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--kinds":
            kinds = True
        elif a == "--tests" and args:
            tests_path = os.path.abspath(args.pop(0))
        elif a == "--words" and args:
            words_path = os.path.abspath(args.pop(0))
        else:
            print(__doc__)
            return 3
    os.environ["AWIG_FOUNDATION_WORDS"] = words_path
    os.environ["AWIG_FOUNDATION_REPO"] = REPO
    try:
        words = _load(words_path, "foundation_words_under_run")
    except Exception as exc:          # the module refuses its own import: every word is no
        print("IMPORT REFUSED: %s: %s" % (type(exc).__name__, exc))
        for wid in IDS:
            print("%s no" % wid)
        print("CHAIN no")
        if kinds:
            print_kinds({}, refused=True)
        return 1
    terms = {fn.word_id: fn.term for fn in words.WORDS + words.CONSTRUCTIONS}
    tests = _load(tests_path, "foundation_tests_under_run")
    groups = {}
    kind_cases = []
    for case in _flatten(unittest.defaultTestLoader.loadTestsFromModule(tests)):
        m = WORD_TEST.match(case._testMethodName)
        if m:
            groups.setdefault(m.group(1).upper() + m.group(2), []).append(case)
        km = KIND_TEST.match(case._testMethodName)
        if kinds and km:
            kw = KIND_WRITING.search(case._testMethodName)
            kind_cases.append((case, "T-K-" + km.group(1), ("C" + kw.group(1)) if kw else None))
    verdicts = {}
    reds = {}
    for wid in IDS:
        cases = groups.get(wid, [])
        if not cases:
            verdicts[wid] = False
            reds[wid] = ["no derive test for this word"]
            continue
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=0).run(unittest.TestSuite(cases))
        verdicts[wid] = result.wasSuccessful()
        reds[wid] = ["%s: %s" % (t.id().split(".")[-1], tb.strip().splitlines()[-1]) for t, tb in result.failures + result.errors]
    for wid in IDS:
        print("%s %s %s" % (wid, terms.get(wid, "?"), "yes" if verdicts[wid] else "no"))
        for r in reds[wid] if not verdicts[wid] else []:
            print("    " + r)
    ok = all(verdicts.values()) and len(terms) == len(IDS)
    print("CHAIN %s" % ("yes" if ok else "no"))
    print("live tie: %d differences" % words.live_tie()[0])
    if kinds:
        ok = print_kinds(kind_groups(kind_cases)) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
