# Roadmap

What is being built now, and what comes next, in order. No dates: a thing appears in the code folder when it can be checked, and nothing is promised by a calendar. [`STATUS.md`](./STATUS.md) says what is true today; this page says what is being worked toward.

**Status tags on this page.** `[v0.91 code]`: in the public code at the tag `v0.91`. `[v0.91 stick]`: shown by the image of the v0.91 stick, in the project's lab on 15 and 16 December 2026 or at the author's start of 19 December 2026 (the author's film); a claim that rests on one start names it. `[v0.7 code]`: in the earlier engine, which is not in the v0.91 code; its public state is `c7-close` (release 4) and the later commit 17c98a2 of the same engine. `[designed]`: designed on paper, not built. `[research]`: a direction of research, not built.

## Now: published as a proof of concept, and still being built

**A live Awig OS from a USB stick.** `[v0.91 stick]` All in memory: our own kernel starts the computer and runs one program, a shell, and the new mathematical constitution decides each act typed there that proposes a change or reads a view. A person acts as the owner; each typed line that proposes an act is decided: allowed with the rule that allowed it, or refused. It decides what is typed at the shell; it does not yet decide what the C part that starts the computer does. No installer and no graphic front; nothing is kept on the stick, and the rows of a sitting end at power-off. It is a proof of concept of the math constitution on a live stick, and work in progress. It is published as a pre-release with v0.91. On 19 December 2026 the author started the stick of this release on an HP laptop and filmed the start (the author's word). The stick takes the place of the installer that this page named in October. The test stick published in `test-stick/` is an earlier image, without a shell.

## Held while that is built

**The installer and the speed pass.** `[designed]` Installing onto a disk is a later, deliberate act. The speed pass is held too: the kernel's memory serving and disk reading, tuned piece by piece, each change checked by the existing tests.

**Actors.** `[designed]` Every program, human login, AI session or driver becomes an actor by one recorded act: its identity sealed, its rule set fixed at birth, its permission the intersection of what it declared, what its invoker holds, and what the rules of the place allow. Refusals recorded like decisions.

## Next, in order

Each is started only when the work before it closes:

1. `[designed]` A real organisation living on the system end to end: its constitution loaded as rows, every seat an actor in its own box.
2. `[designed]` A shared working environment: several people and AI actors acting on one record at the same time, every act attributed, instead of separate sessions side by side.
3. `[designed]` Scale and time: very large records, old rows readable years later, keys rotating, records outliving their machines.
4. `[designed]` Reach: separate records joining by signed handshake, and entry versions of the system that run inside other operating systems, on desktops and phones, each a different performer beneath the same seam, so the meaning of an act does not change with the host.

`[designed]` Further out, on paper, not scheduled: recovery of a working system from any surviving fragment of its record, and many-to-many hosting of organisations.

## A direction of research, not scheduled

`[research]` A language for the core, in which each word of the constitution is a fixed piece of assembly. Nothing is built from it. A private design note exists. [`FOUNDATION.md`](./FOUNDATION.md) names it.

The theory these steps implement is in [`ARCHITECTURE.md`](./ARCHITECTURE.md); what you can run today is in [`STATUS.md`](./STATUS.md).

To follow the work, watch this repository's releases.
