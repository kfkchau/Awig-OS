# Third-party code

The `code/` folder is this project's own, under the licences in [`LICENSING.md`](./LICENSING.md); no bytes of anyone else's code are in it.

The test stick image of October 2026 in `test-stick/` is different: it is a built artefact that carries other people's software, read from the image's own bytes. GRUB 2.12-1ubuntu7.3, the boot loader, under the GPL, source Ubuntu's `grub2` package for that version. Ubuntu's Linux kernel `vmlinuz-6.8.0-134-generic` with twelve of its driver modules (listed in the image's own `cargo/MANIFEST`; the v0.91 stick has five, set out below), under the GPL, source Ubuntu's `linux` package for 6.8.0-134, carried as cargo for a later probe. Inside `sealed.img`, the standard Python 3.12 interpreter and its library with the loader and C library pieces it needs, the same inputs the table below names for the full kernel build, under the PSF licence and the LGPL. All of it is offered here as those licences ask; the project's own parts of the image are GPLv3.

The full kernel build, the one that runs an interpreter and a network connection, takes two inputs from your own machine at build time. `code/src/awigos/body/build.sh` stages them and pins each by its fingerprint; the kernel is built to check the pins at boot and to refuse a mismatch (no v0.91 run of the full build is on record).

| Input | What the build takes | From where | Licence |
|---|---|---|---|
| The Python interpreter | Your system's Python 3.12, which the build script expects at `/usr/bin/python3.12` with its library at `/usr/lib/python3.12` (another version or path needs the script edited), its loader, the C library pieces it needs and its standard library, staged into a sealed image | Your own machine | Python: PSF-2.0. The C library pieces are your system's own copies (LGPL); you stage them; in this local build we redistribute nothing (the stick images do carry other people's programs, as this page sets out) |
| The network worker | lwIP 2.2.0 source, unmodified, with its own example and our configuration only | `apt-get source liblwip-dev` on your machine | BSD-3-Clause |

The plain kernel needs neither. It builds from this repository alone with `gcc`, `binutils` and Python 3, and boots in `qemu`.

## Other people's programs on the proof of concept stick (v0.91)

The image carries other people's programs:

- GRUB 2.12-1ubuntu7.3, as two programs: the loader for UEFI and the loader for old BIOS. The version strings of the UEFI program are in the image (`third-party-versions.txt`); the BIOS loader was written by `grub-mkimage` and `grub-bios-setup`, and `SOURCE-PACKAGES.txt` gives the lab guest's grub packages with equal versions. Source: Ubuntu's `grub2` and `grub2-unsigned` source packages, version 2.12-1ubuntu7.3 (`grub2-unsigned` for the UEFI program's `grub-efi-amd64-bin`; `grub2` for `grub-common` and the BIOS loader).
- Ubuntu's Linux kernel 6.8.0-134-generic with five of its driver files (hid, usbhid, hid-generic, xhci-pci-renesas, xhci-pci): the worker, which this stick runs in a box. Source, as `SOURCE-PACKAGES.txt` names them: `linux-signed` 6.8.0-134.134 for the kernel image and `linux` 6.8.0-134.134 for the five driver files (that file does not say that `linux-signed` holds the kernel code).
- The GNU C Library 2.39. Source: `glibc` 2.39-0ubuntu8.13.
- Python 3.12.3 with its standard library, as Ubuntu's package ships it. Source: `python3.12` 3.12.3-1ubuntu0.18.
- Thirteen libraries (as projects) beside Python. Twelve are files of their own: OpenSSL 3.0.13 (source `openssl` 3.0.13-0ubuntu3.18), zlib 1.3 (`zlib` 1:1.3.dfsg-3.1ubuntu2.3), expat 2.6.1 (`expat` 2.6.1-2ubuntu0.9), SQLite 3.45.1 (`sqlite3` 3.45.1-1ubuntu2.12), bzip2 1.0.8 (`bzip2` 1.0.8-5.1ubuntu0.1), xz 5.4.5 (`xz-utils` 5.6.1+really5.4.5-1ubuntu0.4), ncurses 6.4 (`ncurses` 6.4+20240113-1ubuntu2.2), readline 8.2 (`readline` 8.2-4build1), libffi (`libffi` 3.4.6-1build1), GDBM (`gdbm` 1.23-5.1build1), Berkeley DB (`db5.3` 5.3.28+dfsg2-7) and libcrypt (`libxcrypt` 1:4.4.36-4build1). The thirteenth, libmpdec 2.5.1, is compiled into Python (source `python3.12` 3.12.3-1ubuntu0.18).

In the lab guest (Ubuntu 24.04.4 LTS, read on 16 December 2026) the kernel, the five driver files, the files of Python's bundle and its 1082 files of the standard library were each compared with the guest's own file of the same name and were equal (`third-party-versions.txt`). GRUB's two start programs are equal to no single file of Ubuntu: they were made by GRUB's own tool from the guest's GRUB modules, with a short start text of this project inside, and no line of GRUB's code is changed (by the project's own account). Each source named above is the Ubuntu source package of that name and version, as `SOURCE-PACKAGES.txt` gives it; no source package is attached to this release. Ubuntu publishes each one under that name and version, and Launchpad lists them at `https://launchpad.net/ubuntu/+source/<name>/<version>` (each page answered on 19 December 2026). The project downloaded none of them and has not tried the fetch. The author also provides the source on request. `SOURCE-PACKAGES.txt` names the package of each part, `LICENCES.txt` holds the licence of each part, and `third-party-versions.txt` gives each version and how it was read. `SOURCE-PACKAGES.txt` names a source package for each of its 27 component groups (its section 4: components without a source package line, none); this release does not say that no other part is on the stick.

The lines name each part with its Ubuntu source package and version, as `SOURCE-PACKAGES.txt` of the pack gives them, and `LICENCES.txt` on the release holds whole copyright files and the common licence texts they name. No source package is attached. Whether pointing to Ubuntu's source packages, with the author's offer of the source on request, meets each licence's source condition is not claimed.

---

© Kelvin Chau, 2026 · This document: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
Part of the [Awig OS](./README.md) project.
