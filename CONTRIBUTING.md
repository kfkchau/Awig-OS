# Contributing to Awig OS

Code, design review, documentation, translation (Bahasa Indonesia especially), and criticism of the governance model itself are all welcome. A project about governance keeps a written record of its own decisions, and contributing here works the same way.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

## Before you start

If you have found a security problem, read [`SECURITY.md`](./SECURITY.md) first: it is reported by email and not as a public issue. Read [`GOVERNANCE.md`](./GOVERNANCE.md), which says how decisions here are proposed, discussed and recorded, and [`LICENSING.md`](./LICENSING.md), which says which licence each part of the project is under.

## How a change happens

1. **Propose it in writing.** Open an issue or a pull request that says what you want to change and why.
2. **Discuss it in that thread,** in the open.
3. **A decision is recorded,** accepted or rejected, and kept either way. Keeping the refusals honest is what makes the acceptances mean something.

Big proposals, such as a new layer, a change to the rule format, or anything touching the project's name or licences, start as a written proposal before any code.

## Signing your work

Every commit carries a sign-off line, `Signed-off-by: Your Name <email>`, which `git commit -s` adds for you. It certifies that you have the right to contribute the work under this project's licences (the Developer Certificate of Origin, <https://developercertificate.org/>). You keep your copyright. Your work stays yours, licensed to the project under the licence of the part it belongs to.

## Working with the code

The runnable engine is in the [`code`](./code/) folder. It is generated from a private source repository and checked, never edited by hand. `code/README.md` explains how it is made and how to check it. To fix something in the engine, describe the fix in an issue or a pull request, through the flow above. A pull request against the `code` folder is not merged as it stands, because that folder is made fresh from the source at each release: an accepted fix is made in the source, and it appears in `code` at the next release. Documentation and the files at the root of this repository can be proposed directly.

Keep the part that decides running on Python's standard library alone. `cd code && python3 run_public_suite.py` must keep passing (the figures of its last run are in [`STATUS.md`](./STATUS.md)). `[v0.7 code]` The demonstration and the sixteen checks, with the check 6 that had to be able to fail, belong to the earlier engine. The kernel under `code/src/awigos/body` is freestanding C and assembly: it builds with `gcc` and `binutils`, links no library, and every self-check it prints is meant to have a planted fault, a `PLANT_` name in the C source that you pass to `build.sh` as its third argument and that makes the check fail. A change that adds a check adds its plant.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
