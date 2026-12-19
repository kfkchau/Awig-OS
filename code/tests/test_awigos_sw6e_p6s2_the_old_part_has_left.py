# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a host-side regression module that reads the product's source by its syntax tree
# and lists the files a tree holds; it boots nothing, opens no guest and writes no file of the repository: its plants are made in scratch folders). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P6S2 - THE OLD PART HAS LEFT (part 6, sitting 2; the text planning/exec/AWIG-SW6E-PART-6-THE-RETIRING-NOTHING-OF-THE-PRODUCT-READS-THE-OLD-PART.md section 4 A2; mtr's rulings, board :13754).
THE FOUR PLANTS of A2, each a check that a planted change must turn red while the unplanted tree is green:
(1) NO FILE OF src, tools, tests OR experiment IMPORTS THE OLD PART (import of awigos.kernel or of a hosted package that left, or an import_module of one): a scratch file that imports it is refused. The two dormant exceptions of src/awigos/body
    (mtr :13754 (i)) are NAMED and must be exactly the two that stand: body/gen_rows_digest.py (an import) and body/build.sh (an import text in its GATE branch); planning/ is outside the check.
(2) THE PRODUCT LOADS NO TOOL OF PROOF: the module-level import closure of the product files holds none of the tools of proof; a scratch product file that imports one is refused (a lazy import inside a function is no load).
(3) THE STATE OF A KEY's READING IS UNCHANGED: the reading of tools/constitution/key_state_reader.py over the rd1 cases (60 seeds of the world of tests/test_awigos_sw6e_rd1_...py) has the figure it had at the base (the tree of HEAD d56a92acf,
    before this sitting); a reader made again with one edit gives another figure.
(4) A FILE OF THE LEAVING LIST PRESENT IS REFUSED: none of the 311 files of A0's list (as mgr filed it, board :13753, with mtr's rulings :13754) stands in the tree; a scratch tree that holds one is refused.
The binding read for tests/suite_classes.py is the product file named in PRODUCT: tools/constitution/write_acts.py.
"""
import ast
import hashlib
import importlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for _p in (REPO, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

FOLDERS = ("src", "tools", "tests", "experiment")          # A1 (ii)'s folders (mtr :13754 (b) (1)); planning/ is outside it (evidence and history, never run by the product)
HOSTED = ("awigos.kernel", "awigos.observe", "awigos.subsystems", "awigos.hosting", "awigos.founding.install")
BRIDGE_LEFT = ("auto_recover", "checkpoint", "custody", "identity_token", "kernel_port", "merkle", "mount", "reconstruct", "records_fs", "replay_snapshot", "run_fuse_files", "seal", "fuse_files")
DORMANT_EXCEPTIONS = ("src/awigos/body/build.sh", "src/awigos/body/gen_rows_digest.py")          # mtr :13754 (i): named, never touched (the body is MUST NOT TOUCH)
PRODUCT = ("tools/constitution/loop.py", "tools/constitution/write_acts.py", "tools/constitution/one_writer.py", "tools/constitution/region_query.py", "tools/constitution/derivation_reader.py",
           "tools/constitution/words.py", "tools/constitution/key_state_reader.py", "tools/constitution/copy_reader.py", "tools/constitution/region_store.py", "tools/constitution/vocab_world.py")
PROOF_TOOLS = ("scenarios", "sw6e_comparison")          # the tools of proof that stand (the recorder, the conformance censuses and the mentor probes left)
KEPT_FIGURE = "1f1da355d8a24d340d71fc7f91ce6c55f6769ccdf98034dd2c34dd3217184288"          # the sha256 of the state-of-a-key reading over the rd1 cases, taken at the base (HEAD d56a92acf) by the same function, before any edit of this sitting
RD1 = "test_awigos_sw6e_rd1_the_file_trees_state_at_the_acts_line"

LEAVING_FILES = (
    "src/awigos/bridge/auto_recover.py",
    "src/awigos/bridge/checkpoint.py",
    "src/awigos/bridge/custody.py",
    "src/awigos/bridge/fuse_files.py",
    "src/awigos/bridge/identity_token.py",
    "src/awigos/bridge/kernel_port.py",
    "src/awigos/bridge/merkle.py",
    "src/awigos/bridge/mount.py",
    "src/awigos/bridge/reconstruct.py",
    "src/awigos/bridge/records_fs.py",
    "src/awigos/bridge/replay_snapshot.py",
    "src/awigos/bridge/run_fuse_files.py",
    "src/awigos/bridge/seal.py",
    "src/awigos/founding/install.py",
    "src/awigos/hosting/__init__.py",
    "src/awigos/hosting/interpreter_host.py",
    "src/awigos/kernel/__init__.py",
    "src/awigos/kernel/attestation.py",
    "src/awigos/kernel/authority.py",
    "src/awigos/kernel/blobs.py",
    "src/awigos/kernel/boot.py",
    "src/awigos/kernel/border.py",
    "src/awigos/kernel/canonical.py",
    "src/awigos/kernel/commit.py",
    "src/awigos/kernel/compose.py",
    "src/awigos/kernel/crossing.py",
    "src/awigos/kernel/crypto.py",
    "src/awigos/kernel/erasure.py",
    "src/awigos/kernel/errors.py",
    "src/awigos/kernel/gate.py",
    "src/awigos/kernel/keys.py",
    "src/awigos/kernel/obligations.py",
    "src/awigos/kernel/opdefs.py",
    "src/awigos/kernel/protection.py",
    "src/awigos/kernel/push.py",
    "src/awigos/kernel/reconcile.py",
    "src/awigos/kernel/region.py",
    "src/awigos/kernel/signer.py",
    "src/awigos/kernel/store.py",
    "src/awigos/kernel/syscall_port.py",
    "src/awigos/kernel/vault.py",
    "src/awigos/kernel/views.py",
    "src/awigos/observe/__init__.py",
    "src/awigos/observe/classmap.py",
    "src/awigos/observe/m1_runner.py",
    "src/awigos/observe/process_watch.py",
    "src/awigos/observe/resource_watch.py",
    "src/awigos/observe/seam.py",
    "src/awigos/observe/shadow.py",
    "src/awigos/observe/windows.py",
    "src/awigos/subsystems/__init__.py",
    "src/awigos/subsystems/comms.py",
    "src/awigos/subsystems/devices.py",
    "src/awigos/subsystems/files.py",
    "src/awigos/subsystems/filter.py",
    "src/awigos/subsystems/memory.py",
    "src/awigos/subsystems/scheduling.py",
    "src/awigos/subsystems/sockets.py",
    "tests/b3a_old_part_oracle.py",
    "tests/c8_code_ops_walk.py",
    "tests/ep24b_differential.py",
    "tests/load_row_fixture.py",
    "tools/bench/bench_linux.py",
    "tools/ceremony/w4_first_key.py",
    "tools/conformance/cell_census.py",
    "tools/conformance/effect_order_census.py",
    "tools/conformance/five_families_census.py",
    "tools/conformance/fixtures/__init__.py",
    "tools/conformance/fixtures/config-correct.json",
    "tools/conformance/fixtures/config-deferred.json",
    "tools/conformance/fixtures/config-no-record.json",
    "tools/conformance/fixtures/config-replay-diverges.json",
    "tools/conformance/fixtures/config-wrong-errno.json",
    "tools/conformance/fixtures/fixture_shim.py",
    "tools/conformance/host_crossing_census.py",
    "tools/conformance/marker_census.py",
    "tools/conformance/one_pen_no_delete_census.py",
    "tools/conformance/overlap_checks_census.py",
    "tools/conformance/relation_bar_census.py",
    "tools/conformance/rule_citation_census.py",
    "tools/conformance/stage_metabolism.py",
    "tools/conformance/targets/fixture-correct.json",
    "tools/conformance/targets/fixture-deferred.json",
    "tools/conformance/targets/fixture-no-record.json",
    "tools/conformance/targets/fixture-replay-diverges.json",
    "tools/conformance/targets/fixture-wrong-errno.json",
    "tools/constitution/make_kept_old_code.py",
    "tools/constitution/sw6e_recorder.py",
    "tools/docmap/checkvocab.py",
    "tools/install/copier_program.py",
    "tools/install/first_boot.py",
    "tools/mentor-probes/README.md",
    "tools/mentor-probes/_harness.py",
    "tools/mentor-probes/campaign2_flips_probes.py",
    "tools/mentor-probes/campaign4_sealed_world_probes.py",
    "tools/mentor-probes/conservation_probes.py",
    "tools/mentor-probes/constitution_probes.py",
    "tools/mentor-probes/dictionary_comparison_probes.py",
    "tools/mentor-probes/extinction_matrix_probes.py",
    "tools/mentor-probes/obligation_probes.py",
    "tools/mentor-probes/separation_probes.py",
    "tools/probe/mkseg.py",
    "tools/refound/make_kept_old_gate.py",
)

LEAVING_TESTS = (
    "tests/test_awigos_must_not_a0_census.py",
    "tests/test_awigos_refound_g1_the_grant.py",
    "tests/test_awigos_refound_k1_the_cut_tail_of_a_declared_world.py",
    "tests/test_awigos_refound_k3_the_plain_readers_of_a_declared_world.py",
    "tests/test_awigos_refound_r1_the_rules.py",
    "tests/test_awigos_refound_r2_the_numbers.py",
    "tests/test_awigos_refound_s1_the_stored_form_is_declared_in_row_one.py",
    "tests/test_awigos_refound_s3_the_signed_digested_and_regioned_record_of_a_declared_world.py",
    "tests/test_awigos_rr1e_the_held_envelope.py",
    "tests/test_awigos_th1_the_round_table_rows.py",
    "tests/test_awigos_th1b_the_rows_alone.py",
    "tests/test_boot.py",
    "tests/test_c7_maint_dead_unlink_rmdir_forwards.py",
    "tests/test_c7_maint_file_window_from_record.py",
    "tests/test_c7_p3b_5a_iv_record_pen_caller_named.py",
    "tests/test_c8_actor_classes_frozen.py",
    "tests/test_c8_class_readers_one_band.py",
    "tests/test_c8_code_ops_declare_their_cites.py",
    "tests/test_c8_effect_failed_is_bookkeeping.py",
    "tests/test_c8_every_act_carries_its_rule_set_digest.py",
    "tests/test_c8_every_check_cites_its_rules.py",
    "tests/test_c8_guest_locks_governed.py",
    "tests/test_c8_hold_at_the_gate.py",
    "tests/test_c8_load_act_reads_class_band.py",
    "tests/test_c8_lock_remainders_one_function.py",
    "tests/test_c8_maint_cell_law_enforced_by.py",
    "tests/test_c8_one_establishment_set.py",
    "tests/test_c8_op_declarations_recorded.py",
    "tests/test_c8_p0a_i_axes_founded.py",
    "tests/test_c8_p0a_ii_the_place_view.py",
    "tests/test_c8_p10c_term_check.py",
    "tests/test_c8_p11_classless_established.py",
    "tests/test_c8_p12_marker_census.py",
    "tests/test_c8_p13_declared_overlap.py",
    "tests/test_c8_p14_suffix_reland.py",
    "tests/test_c8_p19b_containment_loops.py",
    "tests/test_c8_p19b_fingerprint_ii_b.py",
    "tests/test_c8_p1_structured_unstructured.py",
    "tests/test_c8_p2_views_are_the_systems.py",
    "tests/test_c8_p3_the_load_act.py",
    "tests/test_c8_p3d_program_acts.py",
    "tests/test_c8_p3e_human_sessions.py",
    "tests/test_c8_p3g_owner_session.py",
    "tests/test_c8_p4_the_sealed_set_is_the_ceiling.py",
    "tests/test_c8_p7b_founding_rules_refuse_retirement.py",
    "tests/test_c8_p7c_scope_shape.py",
    "tests/test_c8_p8b_decide_draft_founding_and_sight.py",
    "tests/test_c8_p9_folds_served.py",
    "tests/test_c8_p9b_derivations_set.py",
    "tests/test_c8_pending_change_read.py",
    "tests/test_c8_region_a_changed_set_arrives.py",
    "tests/test_c8_region_decides_from_its_bundle.py",
    "tests/test_c8_region_pen_file_and_reopen.py",
    "tests/test_c8_region_receipts_its_set.py",
    "tests/test_c8_region_refuses_the_undecidable.py",
    "tests/test_c8_region_rows_return_by_receipt.py",
    "tests/test_c8_region_set_arrives_as_one_segment.py",
    "tests/test_c8_rule_set_floor_carries_the_gate_universals.py",
    "tests/test_c8_rule_set_reads_declared_rules.py",
    "tests/test_c8_s1_relation_identity.py",
    "tests/test_c8_s1b_gate_containment.py",
    "tests/test_c8_stamped_field_not_a_param.py",
    "tests/test_c8_system_actors_read_from_the_row.py",
    "tests/test_c8_tidy_one_reader_each.py",
    "tests/test_c8_ultimate_user_profile.py",
    "tests/test_c8_undeclared_param_refused.py",
    "tests/test_c8_unfounded_cites_get_their_rows.py",
    "tests/test_c8_view_submit_and_repoint.py",
    "tests/test_c9_classify_reader_tidy.py",
    "tests/test_c9_maint27_the_first_key_world_test_pins_the_known_history.py",
    "tests/test_c9_maint63_the_device_window_selects_its_own_devices.py",
    "tests/test_c9_p1e_set_decides_the_gate.py",
    "tests/test_c9_p1f_bundle_names_its_artifacts.py",
    "tests/test_c9_p1i_device_found_act.py",
    "tests/test_c9_p1j0_bundle_carries_its_programs.py",
    "tests/test_c9_p1j_probe_program_carried.py",
    "tests/test_c9_p5c_the_copier_program.py",
    "tests/test_c9_p9d_the_owners_rate_on_the_function_row.py",
    "tests/test_ceiling_check.py",
    "tests/test_checkvocab.py",
    "tests/test_comms.py",
    "tests/test_constitution_tiers.py",
    "tests/test_delta2_founding_domain.py",
    "tests/test_devices.py",
    "tests/test_devices_migrated.py",
    "tests/test_ep05c.py",
    "tests/test_ep07b.py",
    "tests/test_ep08.py",
    "tests/test_ep08b.py",
    "tests/test_ep09.py",
    "tests/test_ep10.py",
    "tests/test_ep11.py",
    "tests/test_ep12.py",
    "tests/test_ep13b.py",
    "tests/test_ep15.py",
    "tests/test_ep16.py",
    "tests/test_ep17.py",
    "tests/test_ep18.py",
    "tests/test_ep19.py",
    "tests/test_ep20b.py",
    "tests/test_ep22.py",
    "tests/test_ep23.py",
    "tests/test_ep24.py",
    "tests/test_ep24b.py",
    "tests/test_ep24c.py",
    "tests/test_ep26.py",
    "tests/test_ep27.py",
    "tests/test_ep27b.py",
    "tests/test_ep28.py",
    "tests/test_ep28_w8.py",
    "tests/test_ep28b.py",
    "tests/test_ep28c_w1.py",
    "tests/test_ep28c_w2.py",
    "tests/test_ep28c_w3.py",
    "tests/test_ep28c_w4b.py",
    "tests/test_ep28c_w4c.py",
    "tests/test_ep28e.py",
    "tests/test_ep28e_w2.py",
    "tests/test_ep28e_w4.py",
    "tests/test_ep28e_w5.py",
    "tests/test_ep28g_w1.py",
    "tests/test_ep28g_w2.py",
    "tests/test_ep28g_w3.py",
    "tests/test_ep28g_w4.py",
    "tests/test_ep28m.py",
    "tests/test_ep28o.py",
    "tests/test_ep28t.py",
    "tests/test_ep30.py",
    "tests/test_ep30_c1.py",
    "tests/test_ep30_c4w.py",
    "tests/test_ep30_c5.py",
    "tests/test_ep30_k2.py",
    "tests/test_ep31.py",
    "tests/test_ep37.py",
    "tests/test_ep38.py",
    "tests/test_ep40.py",
    "tests/test_ep41a.py",
    "tests/test_ep42_review.py",
    "tests/test_ep43_auto.py",
    "tests/test_ep44.py",
    "tests/test_ep46.py",
    "tests/test_ep47b.py",
    "tests/test_ep47c.py",
    "tests/test_ep49c.py",
    "tests/test_f03.py",
    "tests/test_f05.py",
    "tests/test_files.py",
    "tests/test_full_form.py",
    "tests/test_gate.py",
    "tests/test_instr_boundary_sweep.py",
    "tests/test_instr_effect_order.py",
    "tests/test_instr_five_families.py",
    "tests/test_instr_live_vs_replay.py",
    "tests/test_instr_native_control.py",
    "tests/test_instr_refusal_census.py",
    "tests/test_instr_standing_census.py",
    "tests/test_integration.py",
    "tests/test_key_projection.py",
    "tests/test_law_out_of_code.py",
    "tests/test_maint_outside_1.py",
    "tests/test_maint_outside_2.py",
    "tests/test_maint_outside_4.py",
    "tests/test_maint_outside_5.py",
    "tests/test_maint_outside_6.py",
    "tests/test_maint_outside_7.py",
    "tests/test_memory.py",
    "tests/test_memory_migrated.py",
    "tests/test_obligations.py",
    "tests/test_op_defs.py",
    "tests/test_p10_auto_receive.py",
    "tests/test_p12_constitution_survives.py",
    "tests/test_p14_many_records.py",
    "tests/test_p15_stage_metabolism.py",
    "tests/test_p16_paths_ceilings.py",
    "tests/test_p17_honest_state.py",
    "tests/test_p4b_cell_census.py",
    "tests/test_p6_live_stages.py",
    "tests/test_p7_handshake_relation.py",
    "tests/test_p8_two_amendments.py",
    "tests/test_p8b_hardening.py",
    "tests/test_p8b_pairing_enforces.py",
    "tests/test_p9_rule_citation.py",
    "tests/test_phaseb_migrated.py",
    "tests/test_process_watch.py",
    "tests/test_protection.py",
    "tests/test_rd1_recovery_content_read.py",
    "tests/test_rd2_file_times_guard.py",
    "tests/test_rd6.py",
    "tests/test_rd7_fix.py",
    "tests/test_rd8.py",
    "tests/test_resource_watch.py",
    "tests/test_scheduling.py",
    "tests/test_store.py",
    "tests/test_syscall_port.py",
    "tests/test_view_defs.py",
    "tests/test_views.py",
    "tests/test_vt1_new_folds.py",
    "tests/test_vt2_relation.py",
    "tests/test_vt2b_actor_tree_bar.py",
    "tests/test_vt3_tree_seed.py",
    "tests/test_vt3b_derive_serve.py",
    "tests/test_vt3c_migration_not_open_side_effect.py",
    "tests/test_vt4b_conflict_of_interest.py",
    "tests/test_vt6a_pipeline.py",
    "tests/test_vt6c_checks.py",
    "tests/test_vt6d_stamp_founding.py",
    "tests/test_vt7_local_slice.py",
    "tests/test_w4_first_key.py",
)


def imports_of_old_part(source):
    """-> [what]: each way a python source imports the old part or a hosted package that left: an import statement, an import_module call or an __import__ call"""
    hits = []
    for n in ast.walk(ast.parse(source)):
        if isinstance(n, ast.Import):
            hits += ["import " + a.name for a in n.names if a.name == "awigos.kernel" or a.name.startswith(HOSTED) or (a.name.startswith("awigos.bridge.") and a.name.split(".")[2] in BRIDGE_LEFT)]
        elif isinstance(n, ast.ImportFrom):
            m = n.module or ""
            if m.startswith(HOSTED) or (m.startswith("awigos.bridge.") and m.split(".")[2] in BRIDGE_LEFT):
                hits.append("from %s import" % m)
            elif m == "awigos" and any(a.name in ("kernel", "observe", "subsystems", "hosting") for a in n.names):
                hits.append("from awigos import kernel-or-hosted")
            elif m == "awigos.bridge" and any(a.name in BRIDGE_LEFT for a in n.names):
                hits.append("from awigos.bridge import a module that left")
        elif isinstance(n, ast.Call):
            fn = n.func
            name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
            if name in ("import_module", "__import__") and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str) and n.args[0].value.startswith(HOSTED):
                hits.append("%s(%r)" % (name, n.args[0].value))
    return hits


IMPORT_TEXT_SH = re.compile(r"^\s*(?:from|import)\s+awigos\.(?:kernel|observe|subsystems|hosting)\b", re.M)


def importers(root):
    """-> {relative path: [what]} over the python files and the shell files of FOLDERS under root"""
    out = {}
    for top in FOLDERS:
        for dp, dn, fn in os.walk(os.path.join(root, top)):
            dn[:] = sorted(d for d in dn if d not in ("__pycache__", "archive"))
            for f in sorted(fn):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, root).replace(os.sep, "/")
                if f.endswith(".py"):
                    try:
                        with open(p, encoding="utf-8") as fh:
                            h = imports_of_old_part(fh.read())
                    except SyntaxError:
                        continue
                    if h:
                        out[rel] = h
                elif f.endswith(".sh"):
                    with open(p, encoding="utf-8", errors="replace") as fh:
                        h = IMPORT_TEXT_SH.findall(fh.read())
                    if h:
                        out[rel] = ["import text in a shell file"]
    return out


def module_level_imports(source):
    """-> [dotted module names] imported at module level (not inside a function or a lambda), by statement"""
    tree = ast.parse(source)
    lazy = set()
    for f in ast.walk(tree):
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for s in ast.walk(f):
                if isinstance(s, (ast.Import, ast.ImportFrom)):
                    lazy.add(id(s))
    out = []
    for n in ast.walk(tree):
        if id(n) in lazy:
            continue
        if isinstance(n, ast.Import):
            out += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom) and not n.level:
            out.append(n.module or "")
            out += [(n.module or "") + "." + a.name for a in n.names]
    return out


def resolve(root, names, here):
    """the repo files a set of dotted names may mean: from the root (tools.constitution.x), or a bare name beside the importer or in the product's folders"""
    out = set()
    for nm in names:
        parts = nm.split(".")
        for base in ("", "tools/constitution", "tools/refound", "experiment/shell", "experiment", here):
            cand = os.path.join(root, base, *parts) + ".py"
            if os.path.isfile(cand):
                out.add(os.path.relpath(cand, root).replace(os.sep, "/"))
    return out


def product_closure(root, start):
    """the files that the start files load at module level, however deep (the closure over module-level imports)"""
    seen, todo = set(), [s for s in start if os.path.isfile(os.path.join(root, s))]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        with open(os.path.join(root, f), encoding="utf-8") as fh:
            names = module_level_imports(fh.read())
        todo += sorted(resolve(root, names, os.path.dirname(f)) - seen)
    return seen


def proof_loads(root, start):
    return sorted(f for f in product_closure(root, start) if os.path.splitext(os.path.basename(f))[0] in PROOF_TOOLS and f not in start)


def present(root):
    """-> the files of the leaving list that stand under root"""
    return [p for p in LEAVING_FILES + LEAVING_TESTS if os.path.exists(os.path.join(root, p))]


def scratch():
    d = tempfile.mkdtemp(prefix="p6s2-")
    return d


def figure(rd1, reader=None):
    """the sha256 of the state-of-a-key reading over the rd1 cases: for each seed and each act of the world, the situation axes the reader gives (a value or none) in a fixed order"""
    par_mod = reader or rd1.par
    rows = []
    for seed in rd1.SEEDS:
        rec, acts = rd1.make_world(seed)
        for op, p, at in acts:
            got = rd1.read(rec, par_mod, op, p, at)
            rows.append([seed, at, op, sorted((a, repr(v)) for a, v in got.items())])
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode("utf-8")).hexdigest()


class TestNoFileImportsTheOldPart(unittest.TestCase):
    def test_the_tree_imports_none_of_it_but_the_two_named_exceptions(self):
        found = importers(REPO)
        self.assertEqual(sorted(found), sorted(DORMANT_EXCEPTIONS), found)

    def test_the_two_exceptions_are_dormant_branches_of_the_body_that_the_shell_stick_never_takes(self):
        make = open(os.path.join(REPO, "tools", "probe", "make-stick.sh"), encoding="utf-8").read()
        self.assertNotIn("GATE", re.sub(r"MAKE_STICK_GUEST_DIR|GATE_ON", "", make))
        self.assertEqual(len(IMPORT_TEXT_SH.findall(open(os.path.join(REPO, "src/awigos/body/build.sh"), encoding="utf-8").read())), 2)          # its two import lines (237 and 238) in the GATE branch

    def test_the_check_has_no_hit_on_a_comment_a_citation_or_a_living_import(self):
        self.assertEqual(imports_of_old_part("# from awigos.kernel import gate\nx = 'src/awigos/kernel/gate.py:731'\nfrom awigos.bridge.host_seam import host\nfrom awigos.founding import install_not_here_pack\n"), [])

    def test_plant_a_file_that_imports_the_old_part_is_refused(self):
        for text in ("from awigos.kernel import gate\n", "import awigos.kernel.store as s\n", "from awigos import kernel\n", "from awigos.observe import seam\n", "from awigos.bridge import mount\n",
                     "import importlib\nimportlib.import_module('awigos.kernel.compose')\n", "from awigos.founding.install import load_pack\n"):
            self.assertTrue(imports_of_old_part(text), text)

    def test_plant_a_scratch_tree_with_such_a_file_in_a_checked_folder_is_refused(self):
        d = scratch()
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "tools", "x"))
        with open(os.path.join(d, "tools", "x", "reader.py"), "w") as fh:
            fh.write("from awigos.kernel import gate\n")
        os.makedirs(os.path.join(d, "planning", "y"))
        with open(os.path.join(d, "planning", "y", "script.py"), "w") as fh:
            fh.write("from awigos.kernel import gate\n")
        self.assertEqual(sorted(importers(d)), ["tools/x/reader.py"])          # planning/ is outside the folders


class TestTheProductLoadsNoToolOfProof(unittest.TestCase):
    def test_the_closure_of_the_product_holds_none(self):
        self.assertEqual(proof_loads(REPO, PRODUCT), [])
        self.assertGreater(len(product_closure(REPO, PRODUCT)), len(PRODUCT))

    def test_the_closure_is_not_empty_and_names_the_writer_and_the_decider(self):
        c = product_closure(REPO, PRODUCT)
        for want in ("tools/constitution/loop.py", "tools/constitution/write_acts.py", "tools/constitution/one_writer.py"):
            self.assertIn(want, c)

    def test_plant_a_product_file_that_loads_a_tool_of_proof_is_refused(self):
        for tool in PROOF_TOOLS:
            d = scratch()
            self.addCleanup(shutil.rmtree, d, True)
            os.makedirs(os.path.join(d, "tools", "constitution"))
            for f in PROOF_TOOLS:
                open(os.path.join(d, "tools", "constitution", f + ".py"), "w").write("X = 1\n")
            open(os.path.join(d, "tools", "constitution", "write_acts.py"), "w").write("from tools.constitution import %s\n" % tool)
            self.assertEqual(proof_loads(d, ("tools/constitution/write_acts.py",)), ["tools/constitution/%s.py" % tool])

    def test_a_lazy_import_inside_a_function_is_no_load(self):
        d = scratch()
        self.addCleanup(shutil.rmtree, d, True)
        os.makedirs(os.path.join(d, "tools", "constitution"))
        open(os.path.join(d, "tools", "constitution", "scenarios.py"), "w").write("X = 1\n")
        open(os.path.join(d, "tools", "constitution", "write_acts.py"), "w").write("def later():\n    from tools.constitution import scenarios\n    return scenarios\n")
        self.assertEqual(proof_loads(d, ("tools/constitution/write_acts.py",)), [])


class TestTheStateOfAKeyReadsAsAtTheBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rd1 = importlib.import_module(RD1)

    def test_the_figure_over_the_rd1_cases_is_the_one_taken_at_the_base(self):
        self.assertEqual(figure(self.rd1), KEPT_FIGURE)

    def test_plant_a_reader_made_again_with_one_edit_gives_another_figure(self):
        mod = self.rd1.mutated("elif rd[\"effect\"] == UNBIND and key not in roots:", "elif False:")
        self.assertNotEqual(figure(self.rd1, mod), KEPT_FIGURE)

    def test_the_unplanted_remake_gives_the_same_figure(self):
        mod = self.rd1.mutated("    return len(state_fold(record)[\"unread\"])", "    return len(state_fold(record)[\"unread\"])")
        self.assertEqual(figure(self.rd1, mod), KEPT_FIGURE)


class TestNoFileOfTheLeavingListStands(unittest.TestCase):
    def test_none_of_the_files_of_the_list_is_in_the_tree(self):
        self.assertEqual(present(REPO), [])

    def test_the_list_is_whole_and_the_old_part_is_in_it(self):
        self.assertEqual(len(LEAVING_FILES), 103)
        self.assertEqual(len(LEAVING_TESTS), 208)
        self.assertEqual(sum(1 for p in LEAVING_FILES if p.startswith("src/awigos/kernel/")), 26)

    def test_what_must_stay_stands(self):
        for p in ("src/awigos/bridge/__init__.py", "src/awigos/bridge/host_seam.py", "src/awigos/founding/__init__.py", "src/awigos/founding/founding-pack.json", "src/awigos/body/mkdisk.py",
                  "tools/refound/kept_old_gate.py", "tools/constitution/kept_old_code.py", "tools/constitution/sw6e_comparison.py", "tools/probe/cutseg.py", "tools/probe/make-stick.sh"):
            self.assertTrue(os.path.isfile(os.path.join(REPO, p)), p)

    def test_plant_a_scratch_tree_that_holds_a_file_of_the_list_is_refused(self):
        for p in (LEAVING_FILES[0], LEAVING_FILES[-1], LEAVING_TESTS[0], "src/awigos/kernel/gate.py"):
            d = scratch()
            self.addCleanup(shutil.rmtree, d, True)
            os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True)
            open(os.path.join(d, p), "w").write("x = 1\n")
            self.assertEqual(present(d), [p])
        d = scratch()
        self.addCleanup(shutil.rmtree, d, True)
        self.assertEqual(present(d), [])          # the control: an empty tree holds none


class TestSuiteClassesHoldsExactlyTheModules(unittest.TestCase):
    def test_every_module_once_and_no_entry_without_a_module(self):
        import suite_classes
        mods = {f[:-3] for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py")}
        self.assertEqual(set(suite_classes.SUITE_CLASSES), mods)

    def test_plant_an_entry_for_a_module_that_left_is_refused(self):
        import suite_classes
        mods = {f[:-3] for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py")}
        planted = set(suite_classes.SUITE_CLASSES) | {LEAVING_TESTS[0][len("tests/"):-3]}
        self.assertNotEqual(planted, mods)

    def test_suite_classes_names_this_module_once_tree_bound_with_a_literal_its_source_holds(self):
        with open(os.path.join(HERE, "suite_classes.py")) as fh:
            txt = fh.read()
        name = os.path.splitext(os.path.basename(__file__))[0]
        rows = [ln for ln in txt.splitlines() if '"%s"' % name in ln]
        self.assertEqual(len(rows), 1)
        self.assertIn("TREE_BOUND", rows[0])
        literal = re.search(r"'([^']+)'\)", rows[0]).group(1)
        with open(__file__) as fh:
            self.assertIn(literal, fh.read().replace(rows[0], ""))


if __name__ == "__main__":
    unittest.main()
