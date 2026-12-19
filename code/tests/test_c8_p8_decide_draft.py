"""C8 P8 — THE DRAFT'S DECISION IS A FOUNDED ACT (design/56 §3 B9; design/59 Part 1; plan
planning/exec/C8-P8-DECIDE-DRAFT.md, the RE-MINT frozen at sha256 e20cecff…, countersigned archi :4990).

A draft is information an actor created that awaits a decision (design/59 [draft]); before this unit its
decision was not its own act (the ontology census's second gap, design/59). This unit founds DECIDE-DRAFT, a
definition-born operation (one CREATE-OP row in the founding pack): actor the deciding actor, object the draft,
result accepted or refused. The draft's STATUS is DERIVED from the decision rows on read and never stored on
the draft. A second decision on the same draft is refused by name, and a decided draft STAYS decided (no amend
arm; after a refusal the lawful path is a NEW draft; a wrong decision is reached by the standing overturn
machinery — archi :4850's precision).

HOW the plan's words land on this code (each derived from a file, not invented):
  * "the draft" is an information item: its row is CREATE-INFO, whose object is the content itself and which
    carries no payload (kernel/boot.py create_info), so its only record identity is its store-minted seq. The
    decision names it by `draft_seq`, object `record:{draft_seq}` — OVERTURN's founded form for an act about a
    prior record (archi :4986 R3).
  * "one decision per draft" rides the EXISTING fold_threshold kind (opdefs._fold_threshold_check): the count
    of DECIDE-DRAFT rows whose payload draft_seq equals this call's, compared "< 1". The first is admitted at
    count 0, the second refused by name. require_prior was the plan's first spelling and it refuses when NO
    matching prior exists (opdefs.py, the require_prior arm), so it would refuse the FIRST decision — the
    in-suite control below keeps that mistake visible (archi :4986 R1).
  * "the decision names a real draft" is a gate step beside the rule-retirement one
    (gate._draft_decision_step): the named seq must be a record already written, never a border crossing, and
    an information item (archi :4986 R2).

  A1  DECIDE-DRAFT is a founded act: the deciding actor decides a draft, result accepted or refused, recorded
      as its own row. PLANT: a result outside {accepted, refused} admitted -> reds.
  A2  the draft's status is DERIVED: awaiting with no decision row, decided with one; kill and replay give the
      same status. PLANT: status read from a stored field on the draft; a decided draft reading awaiting.
  A3  a second decision on the same draft is refused by name (fold_threshold); the first is admitted.
      PLANT: a second decision admitted; the first refused (the require_prior mistake re-planted).
  A4  no new field on the draft: its row is byte-identical before and after; the decision is one new row.
      PLANT: a status stored on the draft -> the byte-diff reds.
  A5  the border's crossing decision is untouched (COEXIST): the border appends no DECIDE-DRAFT, a decision
      elsewhere leaves the crossings fold unchanged, and a DECIDE-DRAFT naming a crossing is refused by name.
  A6  founding form: one CREATE-OP row, cell S, params draft_seq + result declared structural; op-population
      96 -> 97; OP_CHECKS 19; ATTESTED 88; founding 1.60.0 -> 1.61.0; the name trips no substring filter.
  A7  the decision names a real draft: a missing seq, a not-yet-written seq, a border crossing, or a record
      that is not an information item is refused by name at the gate step, recorded; an information record is
      admitted. PLANT: the step removed -> a decision on a crossing or a missing seq admitted -> reds.
"""

import ast
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

OP = "DECIDE-DRAFT"
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")



DRAFT_CONTENT = "a draft awaiting a decision"


def _grant_sight(gate, actor, content=DRAFT_CONTENT):
    """C8 P8b GRANT RE-POINT (archi :5020 (5)): a decider must hold sight of the draft it decides. The owner grants
    `actor` read of the draft's object — a CREATE-INFO's object is its content, and a GRANT-READ names an item by
    its name — before it decides. Granted before the draft is written where a test pins seq arithmetic."""
    return gate.execute("GRANT-READ", "owner", {"grantee": actor, "target": content})


def _draft(gate, actor="alice", content=DRAFT_CONTENT):
    """A draft: information an actor created (design/59 [draft]) — a CREATE-INFO row."""
    return gate.execute("CREATE-INFO", actor, {"content": content})


def _decide(gate, actor, draft_seq, result="accepted"):
    return gate.execute(OP, actor, {"draft_seq": draft_seq, "result": result})


def _rows(store):
    return list(store.by_action(OP))


def _status_from_rows(store, draft_seq):
    """THE RECOMPUTE-FROM-ROWS ORACLE, written here and never imported: the FIRST DECIDE-DRAFT row whose
    payload names this draft decides it; none reads awaiting. It reads no field of the draft's own row."""
    for e in store.all():
        if e.get("action") == OP and (e.get("payload") or {}).get("draft_seq") == draft_seq:
            return ("decided", e["payload"]["result"])
    return ("awaiting", None)


def _refusals(store):
    return [e for e in store.all() if e.get("action") == "op-refused"]



def _literal_filter_hits(source, name):
    """THE NAME SWEEP, as a function so its own control can show it fails: string literals in `source` that
    are proper substrings (3+ chars) of `name`, used as the left of `in`/`not in` or as the argument of
    startswith/endswith/find/count/search/match/fullmatch. (C8 P7's sweep, re-used by value.)"""
    subs = {name[i:j] for i in range(len(name)) for j in range(i + 3, len(name) + 1)} - {name}
    hits = []
    for node in ast.walk(ast.parse(source)):
        lit = None
        if isinstance(node, ast.Compare) and isinstance(node.left, ast.Constant) \
                and isinstance(node.left.value, str) and any(isinstance(o, (ast.In, ast.NotIn)) for o in node.ops):
            lit = node.left.value
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) \
                and node.func.attr in ("startswith", "endswith", "find", "count", "search", "match", "fullmatch") \
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
            lit = node.args[0].value
        if lit is not None and lit in subs:
            hits.append((node.lineno, lit))
    return sorted(hits)


class TestA6FoundingForm(unittest.TestCase):
    """A6 — DECIDE-DRAFT enters as one CREATE-OP row, cell S, params draft_seq + result declared structural;
    op-population 96 -> 97; OP_CHECKS 19 (the refusals ride value_domain + fold_threshold); ATTESTED 88 (no new
    module); founding 1.60.0 -> 1.61.0; the name trips no op-substring filter."""



    def test_control_the_name_sweep_can_fail(self):
        planted = "ops = [n for n in names if 'DRAFT' in n]\nok = name.startswith('DECIDE')\n"
        self.assertEqual([lit for _, lit in _literal_filter_hits(planted, OP)], ["DRAFT", "DECIDE"])



if __name__ == "__main__":
    unittest.main()
