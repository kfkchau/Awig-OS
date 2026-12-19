"""C8 P7 — RETIRE-RULE AS A FOUNDED ACT (design/56 §3 B8; plan planning/exec/C8-P7-RETIRE-RULE.md).

Awig OS had no act that ENDS a rule: operations retire by RETIRE-OP, while a rule was only ever overwritten by
a later row of the same id. This unit founds RETIRE-RULE, a definition-born operation (a CREATE-OP row in the
founding pack): actor SYSTEM or a rule-holder carrying the amendment authority the rule names, object the
rule. Its row is folded by the rule views, so a retired rule binds nothing after its retirement row. The
constitutional tier refuses retirement through the system (CONST-SELF-PROTECT, riding the constitution
guard's rule branch); only the founding's own actor, at genesis above the gate, can end one.

HOW the plan's words land on this code (each derived from a file, not invented):
  * "the amendment authority the rule names": a law carries its binding SCOPE (J5; gate._act_space) and is
    amended by CREATE-RULE on its rule_id in that scope, as info of kind "law" (design/31 J3). So a retire
    CITES a scope (`scope`, required: "the cited amendment authority"), and the gate checks (1) that the
    cited scope IS the space the rule names and (2) that the retirer passes the gate's own authority question
    for the counterfactual amendment, covers(actor, CREATE-RULE, law, that space). The root chain-end and
    SYSTEM are exempt exactly as in the authority step. The act itself still crosses the ordinary authority
    step (a grant covering RETIRE-RULE), as every act does.
  * "mirroring RETIRE-OP": the retirement is recognised by its ACT (action RETIRE-RULE), in the rule fold and
    at the gate's draft check, as RETIRE-OP's is (views._op_definitions; the constitution guard's branch d).
  * "object the rule": a rule whose ONLY fold is the rule view. A record whose kind has its own lifecycle fold
    (op_definition, view_definition, obligation, seam_act_definition) is refused, so the record never carries
    a retirement that its own fold would not honour.

  A1  a retired rule binds nothing after its retirement row; before the row it still binds (as-of,
      replay-stable). PLANT: the fold ignoring the retirement row -> the rule still binds -> reds.
  A2  a constitutional rule refuses retirement through the system, by name, for every actor.
      PLANT (L19): the guard admitting it -> reds.
  A3  a retire without the named amendment authority is refused by name and recorded.
      PLANT: an unauthorised retire admitted -> reds.
  A4  the retirement is ONE appended row; nothing prior is rewritten or removed; the history stays readable;
      a replay derives the same retired state. PLANT: a retirement that removes a prior row -> reds.
  A5  founding form and blast radius: a CREATE-OP row with its params declared in the META; op-population
      95 -> 96 (the manager's MECHANICAL delta: the plan's 94 -> 95 was frozen before SUBMIT-VIEW landed);
      the name trips no op-substring filter; ATTESTED 88; OP_CHECKS 19; founding 1.59.0 -> 1.60.0.
"""

import ast
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

OP = "RETIRE-RULE"
MOTHER = "space:root"
RULE = "NO-ALICE-INFO"
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")



def _found_dont(gate, rid=RULE, who="alice", scope=MOTHER, actor="owner"):
    """A runtime rule WITH TEETH IN THE FOLD: a targeted full-form don't (the full-form pass reads it from
    active_rules), so 'binds' and 'binds nothing' are observed on a real act, not asserted."""
    return gate.execute("CREATE-RULE", actor, {
        "rule_id": rid, "polarity": "-", "when": [{"action": "CREATE-INFO", "actor": who}],
        "then": [{"refuse": rid}], "text": f"{who} may not mint an information object", "scope": scope})


def _retire(gate, actor, rid, scope=MOTHER, **extra):
    return gate.execute(OP, actor, {"rule_id": rid, "scope": scope, **extra})


def _last(store):
    return store.events[-1]


def _pre_p7_active_rules(store, as_of=None):
    """THE PRE-P7 FOLD, reproduced as a legacy oracle for the in-suite controls: latest-wins, tier-aware, and
    BLIND to a retirement row. Every A1 'binds nothing' assertion is shown to discriminate against it."""
    rules = {}
    for e in store.all(as_of):
        p = e.get("payload") or {}
        rid = p.get("rule_id")
        if rid is not None:
            if rules.get(rid, {}).get("tier") == "constitutional" and p.get("tier") != "constitutional":
                continue
            rules[rid] = {**p, "seq": e["seq"]}
    return rules



def _literal_filter_hits(source, name):
    """THE NAME SWEEP, as a function so its own control can show it fails: string literals in `source` that
    are proper substrings (3+ chars) of `name`, used as the left of `in`/`not in` or as the argument of
    startswith/endswith/find/count/search/match/fullmatch."""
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
    return sorted(hits)                                                  # ast.walk is breadth-first: line order


class TestA5FoundingFormAndBlastRadius(unittest.TestCase):
    """A5 — RETIRE-RULE enters as a CREATE-OP row in the pack with its params declared in the op META;
    op-population 95 -> 96; the name trips no op-substring filter; ATTESTED 88 (no new module); OP_CHECKS 19
    (the refusals ride the existing guard and authority machinery); founding 1.59.0 -> 1.60.0."""



    def test_control_the_name_sweep_can_fail(self):
        planted = "ops = [n for n in names if 'RULE' in n]\nok = name.startswith('RETIRE')\n"
        self.assertEqual([lit for _, lit in _literal_filter_hits(planted, OP)], ["RULE", "RETIRE"])



if __name__ == "__main__":
    unittest.main()
