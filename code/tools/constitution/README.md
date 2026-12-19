<!-- Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. Vocabulary is OS-architecture (a package of the deciding code and the way it is imported). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md. -->
<!-- doc: class=TOOL-README status=LIVE supersedes=- superseded-by=- verified=2026-11-13 -->
# tools/constitution: the deciding code as one package

- Its paper is design/79-THE-FOUNDATION-AS-FORMULAS.md. The paper stays where it is.
- A caller outside imports a module by name: `from tools.constitution import words`.
- A module inside imports a sibling by relative import: `from . import words`. No module loads another by its file path.
- A script run by its path (`python3 -I tools/constitution/row_check.py ...`) carries a four-line prologue that puts the repository root on the path and names the package.
- A planted copy of one file is loaded under a name inside the package; its relative imports find the real siblings.
- `pinned/` holds the pinned copies of the ledger and of design/79 that `words.py` reads.
