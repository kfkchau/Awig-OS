---
name: Proof of concept stick report
about: What the proof of concept stick did on your computer, pass or fail
title: "PoC stick report: <make and model>"
labels: poc-stick-report
---

Read the page for testers first: https://github.com/kfkchau/awig-os-sticks#readme. Start the stick only on a computer you can afford to lose.

**Image SHA-256 you checked** (the unpacked .img):

**Computer make, model and processor** (the processor if you know it):

**Firmware mode**: UEFI / old BIOS / not sure

**The two firmware settings, as you set them**: Secure Boot (off / on / could not change it); the processor's virtualization (on / off / could not find it)

**Which keyboard gave the keys**: a USB keyboard / the computer's own keyboard / neither

**The last stage it reached** (one of):
- black screen after one minute
- the kernel's lines appeared, then it stopped before the shell's first screen
- the first screen appeared, and no key was read
- the shell took keys but gave an answer that was not expected, or no read back, or the sitting did not end
- keys were read, and `CREATE-OP DEMOONE DEMOONE` was answered
- something else

**The act you typed and the first lines of its answer**, typed as they appear (the line with ALLOWED or the no, the rule it names, and the lines about rows):

**Did "read back equal" show?** yes / no

**The last line on the screen** (typed as it appears):

**How long you waited before the shell's first screen** (about):

**A photo of the screen** (optional; the screen only):

**Anything else** (optional):

Take private details out of what you type before you post: this form is public. A suspected security fault goes to `security@rootrebuilder.org`, not into this form.

Nothing else about you is wanted. A photo can carry your phone's location in its metadata: switch location tagging off or strip it first. Your report becomes one dated row in the list of machines on STATUS.md, with your handle if you want it there: yes / no
