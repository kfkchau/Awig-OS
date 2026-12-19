"""THE EVIDENCE OUT FOLDER -- the estate's one home for WHERE a test module writes the files a run produces
[C9-MAINT-65, 2026-10-24].

This is not a test file (the suite's discovery pattern is `test_*.py`); it is a library the suite's files
import, in the shape tests/era_pin.py established.

WHY IT EXISTS. Two acceptance modules (test_c9_p2a_machine_shapes, test_c7_maint_5b_cwd_and_import_path) wrote the
text a nested boot printed, a table and two counts into the FILED evidence folder of a closed unit on every run, so
a run changed the evidence it is judged by (board :7923: 36 files overwritten by one gate, one added). A filed
folder is a read-only input. A run's own output goes here.

THE ONE FUNCTION
    out_dir(unit_name)
        AWIGOS_EVIDENCE_OUT set   -> <that path>/<unit_name>, created if absent. A builder who wants the files in
                                     the unit's own OPEN evidence folder sets the variable to that folder.
        AWIGOS_EVIDENCE_OUT unset -> a FRESH directory under the system temp folder, named for the unit
                                     (tempfile.mkdtemp), so two calls give two different, empty paths and a
                                     stale file from an earlier run cannot be read as this run's.
    It creates the directory and nothing else. A gate run sets nothing and writes nowhere under planning/.
    When it makes a fresh directory it says where, once, on stderr, so the operator can find what the run wrote.

THE ONE HELPER
    resolve(scratch, filed, name)
        the path of `name` in `scratch` if scratch is a directory this run has written into and the file is there,
        else the path of `name` in `filed`. A module that writes a table and reads it back inside one run reads its
        own copy; a host-only run that wrote nothing reads the filed one. It never creates anything.
"""
import os
import sys
import tempfile

ENV = "AWIGOS_EVIDENCE_OUT"
_MAX_PREFIX = 100


def out_dir(unit_name):
    base = os.environ.get(ENV)
    if base:
        path = os.path.join(base, unit_name)
        os.makedirs(path, exist_ok=True)
        return path
    path = tempfile.mkdtemp(prefix="awigos-evidence-%s-" % unit_name[:_MAX_PREFIX])
    sys.stderr.write("EVIDENCE-OUT %s -> %s\n" % (unit_name, path))
    return path


def resolve(scratch, filed, name):
    if scratch is not None:
        p = os.path.join(scratch, name)
        if os.path.exists(p):
            return p
    return os.path.join(filed, name)
