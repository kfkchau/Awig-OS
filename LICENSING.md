# Licensing of Awig OS

This page says, in plain language, which license applies to each part of Awig OS, and why. The legally binding texts are the license files it points to; where a summary on this page and a license text differ, the license text governs.

The license is this project's first rule: written down, legible to everyone, binding on everyone, and heaviest on the strongest. A project about accountable power should be governed by an instrument that holds power accountable, starting with whoever forks it.

---

## 1. The structure at a glance

| Layer | What it covers | License | In one sentence |
|---|---|---|---|
| **Core** | The operating-system code: the part that decides (the tools under `code/tools/constitution` and `code/tools/refound`, and the shell under `code/experiment`), the seam under `code/src/awigos/bridge`, the rulebook as data under `code/src/awigos/founding`, and the machine's own kernel in C and assembly under `code/src/awigos/body`, and the tools and tests under `code/tools/probe`, `code/tools/release` and `code/tests`, all shipped in the v0.91 code. | **GPLv3** | Use it freely for anything; if you pass a copy on, changed or not, you pass it on under this same license, with its source. Each copy comes with these rights for the term of copyright, as long as the license's conditions are kept. |
| **Ring** | SDKs, client libraries, rule-format tooling, examples. No Ring component ships in the v0.91 code; `LICENSE-APACHE` is included as the standing text for them. | **Apache License 2.0** | Do anything, including building closed commercial products on top. Keep the notices. Contributors grant patent rights. |
| **Text** | Documentation and specification text: this file, the README, `ARCHITECTURE.md`, `GOVERNANCE.md`, `STATUS.md`, `ROADMAP.md`, `METHOD.md`, `RELEASES.md`, `SECURITY.md`, `CONTRIBUTING.md`, `NAMING.md`, `WHAT-THIS-IS-FOR.md`, `FOUNDATION.md`, `THIRD-PARTY.md`, the papers under `design/`, the project mark at `assets/awig-mark.png`, and the docs shipped under `code/` (`code/README.md`, `code/LICENSING.md`). | **CC BY 4.0** | Share and adapt freely for any purpose, with attribution. |
| **Images (October)** | The test stick image of October 2026 in `test-stick/`: this project's kernel and build under Core, assembled with GRUB and an Ubuntu Linux kernel (GPL) and the sealed Python 3.12 interpreter with its library and loader pieces (PSF, LGPL), with sources named in `THIRD-PARTY.md`. | **GPLv3** for ours; theirs as named | The image is a mixed artefact; every part names its licence. |
| **Images (v0.91)** | The proof of concept stick of v0.91, published as a pre-release in a separate repository: this project's kernel and shell under Core, assembled with GRUB, Ubuntu's Linux kernel with five of its driver files (GPL), the GNU C Library, Python 3.12.3 and thirteen libraries, with sources named in `THIRD-PARTY.md`. | **GPLv3** for ours; theirs as named in `LICENCES.txt` of the release | The image is a mixed artefact; every part names its licence. |

**Using Awig OS does not make your software GPL.** Running programs on Awig OS, calling its interfaces, writing rules in its rule format, or building applications and services on top of it does not extend GPLv3 to your code. The license's duties attach to the Core and to any work based on it that you pass on, changed or not. This is the same boundary promise that lets the whole software industry run on Linux.

## 2. What each license means in practice

### 2.1 Core: GNU General Public License v3 (GPLv3)

The header that section 4 shows reads `GPL-3.0-or-later`: version 3 of the license or, at your option, any later version. This page says GPLv3 for short.

Plain meaning:

- **You may** use it for anything, including commercially; study it, modify it, redistribute it, and charge for distribution and services.
- **You must**, if you pass a copy on, changed or not, pass it on under GPLv3, keep the notices intact, and give the source code with it or offer it in one of the ways the license text names.
- **You may not** take the Core private. Anyone who passes on a changed Core must pass it on under GPLv3, with its source. When the Core is passed on inside a consumer product, the license asks that the product's owner also gets what is needed to install a changed version on it; the license text names the cases and one exception. A system whose promise is inspectable governance is not meant to be sold in a sealed box.
- **Patents**: every contributor grants the patent rights needed to use their contribution. The license does not let you sue anyone over a patent for using the Core, and breaking a term of the license can end your rights under it.

Why GPLv3 for the Core: the product of Awig OS is not capability. It is a guarantee: one rule format, traceable permission, glass-box AI. A closed fork would carry the brand of accountability with the accountability removable. GPLv3 is the tamper-seal that makes the guarantee travel with the code.

Canonical text: the file [`LICENSE`](./LICENSE) in this repository must contain the **verbatim** GPLv3 text from <https://www.gnu.org/licenses/gpl-3.0.txt>. Do not retype or reformat it. Copy it exactly.

### 2.2 Ring: Apache License 2.0

Plain meaning: take it, use it, modify it, embed it in closed commercial products. Keep the copyright and attribution notices, and the NOTICE file if present. Contributors grant patent rights; a person who sues anyone alleging that the work infringes a patent loses, from the day of the suit, the patent licenses that this license gave that person for the work.

Why Apache for the Ring: everything that helps others build on Awig OS should travel with as little friction as possible. The Ring is how the mission spreads. The Core is how it stays honest.

Canonical text: the file [`LICENSE-APACHE`](./LICENSE-APACHE) must contain the verbatim Apache 2.0 text from <https://www.apache.org/licenses/LICENSE-2.0.txt>.

### 2.3 Text: Creative Commons Attribution 4.0 International (CC BY 4.0)

Plain meaning: copy, redistribute, remix, transform, and build upon all documentation and specification text in this repository, for any purpose, even commercially, provided you give appropriate credit, give a link to the license, and say whether you changed anything.

Why CC BY for text: the ideas, the philosophy, the governance model, the specification, should travel at full speed with mandatory attribution. The theory infrastructure this project implements is published under the [Open Governance Standard](https://github.com/kfkchau/Open-Governance-Standard) umbrella, including the [Open Meta-Governance Standard](https://github.com/kfkchau/Open-Meta-Governance-Standard/), already under CC BY 4.0. This repository's text follows the same rule and the same attribution.

Canonical text: [`LICENSE-DOCS`](./LICENSE-DOCS), from <https://creativecommons.org/licenses/by/4.0/legalcode.txt>.

## 3. Contributions: Developer Certificate of Origin (DCO)

All contributions carry a **DCO sign-off**: add `Signed-off-by: Your Name <email>` to each commit (`git commit -s`), certifying you have the right to submit the work under this project's licenses (per <https://developercertificate.org/>).

Two consequences, stated openly:

1. **You keep your copyright.** Contributors are not asked to assign copyright. Your work remains yours, licensed to the project under the layer's license.
2. **The project keeps steering room.** The original author remains the copyright holder of the project's own code and may, if capture of the commons through loopholes ever emerges (for example, cloud-stripping of the Core), adopt stronger copyleft terms for **future versions**. Already-released code remains under its released license forever. This possibility is recorded here so that no one is ever surprised by it.

## 4. Per-file headers

Every Python source file in the Core under `code/src` begins with the SPDX header the renderer stamps (the C and assembly files carry a shorter SPDX header of their own):

```
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Kelvin Chau and AWIG OS contributors
#
# This file is part of AWIG OS.
# AWIG OS is free software: you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option)
# any later version. See the LICENSE file for details.
```

Ring files use `SPDX-License-Identifier: Apache-2.0`. Documentation files carry the CC BY 4.0 footer, except `NAMING.md`, `ROADMAP.md` and `WHAT-THIS-IS-FOR.md`, which carry none; the README closes with its own licence lines.

## 5. What this licensing does not do

- It does **not** grant or imply any trademark rights. There are none. See the Naming Commitments in [`NAMING.md`](./NAMING.md).
- It does **not** restrict anyone's traditional, cultural, or community use of the words *awig*, *awig-awig*, or *subak*. Those words belong to their communities, not to this project.
- It does **not** make software that merely runs on, targets, or interoperates with Awig OS subject to the GPL.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project, delivered under the [Open Governance Standard](https://github.com/kfkchau/Open-Governance-Standard).
For attribution, citation, or inquiries: [https://au.linkedin.com/in/kfkchau](https://au.linkedin.com/in/kfkchau)
