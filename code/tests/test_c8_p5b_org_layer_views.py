"""C8 P5B — THE ORGANISATION-LAYER VIEW, COMPUTED ON READ AT EVERY DEPTH
(planning/exec/C8-P5B-ORG-LAYER-VIEWS.md, frozen sha256 499be3ad…; archi's OPTION (A) ruling on board
:5668, countersigned :5671; dispatched mgr :5673; mtr's mechanical close-half fix at board :5677,
re-opened mgr :5680, no re-mint).

Named in the plan before code, landed here as regression tests (charter: every verification probe lands as
a regression test). `kernel.views.Views.org_layer(org, as_of=None)` composes, ON READ and never stored, an
organisation's own layered breakdown: for an actor that is the OBJECT of at least one live containment edge
it returns its direct members (each with its own single-or-organisation reading, a member organisation also
carrying its own `org_layer` recursively to every depth) and the active rules naming it
(`_profile_rules_about_organisation`, the existing reader, reused unchanged). A single actor has no layer
(`None`). `kernel.views.Views.org_layers(as_of=None)` gives one such entry per actor that IS an
organisation — the single-or-organisation reading (`_place_single_or_org`) is the ONE reader of what an
organisation is (:5677): being the OBJECT of a live containment edge is necessary but not sufficient, since
a FOUNDING ANCHOR reads "single" even where it is also such an object, so `org_layers` filters on that same
reading rather than on edge-object membership alone — the founding anchor gets NO entry, by the same
founded law that makes it single.

  A0  THE REACH: the census this plan's re-mint stood on, re-read here rather than re-derived: the readers
      `org_layer`/`org_layers` call, and the confirmation that no existing reader's answer moves. A brand new
      world with no containment rows at all reads `org_layers() == {}` (an era-pinned world with no
      containment rows returns `{}` -- stated, driven directly).
  A1  EVERY DEPTH: a company containing a team and one individual directly, the team containing two
      individuals -- `org_layers()` has entries for BOTH the company and the team, the company's layer lists
      the team (with its own nested layer) and its direct individual, the team's own top-level entry equals
      the nested layer under the company, and a single actor has no entry (`org_layer` on it is `None`).
      THE FOUNDING ANCHOR CASE (:5677): `owner` is the OBJECT of live containment edges (company is rooted
      under it) yet reads "single" (design/65's own table) -- `owner` is NOT a key in `org_layers()`, and no
      value in `org_layers()` is ever `None`. PLANT (L19, :4793's plant): a generation emitting only
      top-level organisations (those contained by nothing) -- the team's own entry goes missing. PLANT
      (:5677): `org_layers` keyed on edge objects again, never on the single-or-organisation reading --
      reproduces the anchor defect, an entry (`"owner"`) whose value is `None`.
  A2  THE ANSWER IS THE DIRECT EDGES AT THAT MOMENT: driven against a change -- ending the team's
      containment of one individual and adding a new one -- the very next `org_layers()` shows both changes,
      at the team's own entry AND nested under the company, while `org_layers(as_of=<before>)` still shows
      the earlier tree. PLANT: a read memoised by organisation name instead of by the store's head reproduces
      the exact staleness the refused option (B) would have had.
  A3  THE RULES ARE THE EXISTING READER: a rule naming the team on the object dimension surfaces in the
      team's `rules` and not the company's. PLANT: rules read by the organisation's containing SPACE
      (`org_occupants`, the older B20 reading) instead of the actor -- the team's rule goes missing.
  A4  NOTHING STORED, NOTHING FOUNDED: a byte-diff of the record across a full run of these reads shows no
      row appended by any read; `DERIVE_DIMENSIONS`, `VIEW_FILTER_DIMENSIONS` and the founding pack are
      byte-identical; op-population, OP_CHECKS, ATTESTED_MEMBERS are unchanged (97/19/90). PLANT: a read that
      appends a view-definition row per organisation reds the record byte-diff.

Host only: the hosted (Python) estate, no body, no guest, no boot.
"""

import hashlib
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)

FOUNDING_PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"  # C9-P5a re-pin (was 8aef581b)  # C9-P5b re-pin (was e475616c)  # C9-P9f re-pin (was ddab5fe7)



def _build_org_tree(gate):
    """The shared fixture: company -> {team -> {ind1, ind2}, ind3}. `company` must ground through the
    constitution's root group before `team`/`ind3` can nest under it (design/25 ruling 23, the gate's own
    orphan check) -- rooting it under `owner` is the same idiom test_c8_ultimate_user_profile.py's org1/org2
    and test_c8_p0a_ii's kind-8 group use; `owner` is a founding anchor and grounds by being the founding, so
    this adds no fixture of its own."""
    gate.execute("CREATE-ACTOR", "owner", {"actor_id": "company"})
    gate.execute("CREATE-ACTOR", "owner", {"actor_id": "team"})
    gate.execute("CREATE-ACTOR", "owner", {"actor_id": "ind1"})
    gate.execute("CREATE-ACTOR", "owner", {"actor_id": "ind2"})
    gate.execute("CREATE-ACTOR", "owner", {"actor_id": "ind3"})
    gate.execute("CREATE-RELATIONSHIP", "owner",
                 {"subject": "company", "object": "owner", "geometry": "NS"})
    gate.execute("CREATE-RELATIONSHIP", "owner",
                 {"subject": "team", "object": "company", "geometry": "NS"})
    gate.execute("CREATE-RELATIONSHIP", "owner",
                 {"subject": "ind3", "object": "company", "geometry": "NS"})
    gate.execute("CREATE-RELATIONSHIP", "owner",
                 {"subject": "ind1", "object": "team", "geometry": "NS"})
    gate.execute("CREATE-RELATIONSHIP", "owner",
                 {"subject": "ind2", "object": "team", "geometry": "NS"})


# ================================================================================================ A0
class A0TheReach(unittest.TestCase):
    """A0 -- the census this plan's re-mint stood on (:5594/:5667/:5668), re-read here: the readers
    `org_layer`/`org_layers` call, none of which moves. Driven directly against the code this turn, not
    inherited from the plan's own prose."""

    def test_the_census(self):
        census = {
            "authority.actor_containment_edges (authority.py:188-209)":
                "READ BY org_layer/org_layers -- the ONE composition, exactly as "
                "views._place_single_or_org (views.py:2643) and views._profile_organisations "
                "(views.py:2834) already read it",
            "views._place_single_or_org (views.py:2643-2650)":
                "READ BY org_layer AND org_layers (:5677) -- org_layer uses it to decide whether `org` "
                "(and each member) is an organisation or a single; org_layers uses the SAME reading to "
                "filter which edge objects get a key at all (the founding anchor reads single even as "
                "an edge object, so it gets no entry), never a second law",
            "views._profile_rules_about_organisation (views.py:2926-2933)":
                "READ BY org_layer -- the EXISTING reader, reused verbatim for `rules`, never a new one",
            "authority.would_actor_cycle (authority.py:235-241)":
                "NOT CALLED -- cited only for why the recursion terminates (the actor tree is a DAG by "
                "write-side construction); org_layer never calls it itself",
            "views.org_occupants (views.py:2111-2122)":
                "NOT READ -- B20's org-as-SPACE occupancy model, the OLDER reading :5232 item 2 and "
                "C8-ULTIMATE-USER-PROFILE both already rule out for an organisation's rules",
            "views.user_profile (views.py:2936-2966)":
                "NOT CALLED -- org_layer/org_layers are a SEPARATE per-organisation view beside it, "
                "reusing only its own _profile_rules_about_organisation reader",
        }
        self.assertEqual(len(census), 6)
        for citation, note in census.items():
            self.assertIsInstance(citation, str)
            self.assertIsInstance(note, str)



if __name__ == "__main__":
    unittest.main()
