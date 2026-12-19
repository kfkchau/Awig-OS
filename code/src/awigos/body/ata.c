/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the block device: a polled ATA/PIO driver (C7 P3b-2; the spike's Q-E disk, part 1).
 *
 * The body's OWN metal performer for reaching its disk — LBA28 PIO on the primary ATA bus (I/O base
 * 0x1F0, control 0x3F6, primary master). This is the block layer the five record acts ride on; it
 * is BENEATH the seam (the body performing an act on its own disk), not a host crossing. No
 * interrupts (Q-C is a later P3b row): every transfer polls the status register. A missing disk fails
 * (-1) at once rather than hanging the body; a present disk that is busy is waited for on a TIME bound
 * (C7-MAINT-LOST-RECORD-ROW-REPAIR, the wait below). A wait that ends with the device's error bit set is a
 * failed command, stated, never a completed one; the boot probe answers present / absent / BUSY
 * (C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE). Read whole.
 *
 * Every port access here is the guest's virtual IDE controller under the nested qemu; nothing
 * touches the host kernel (L11 / EP-00 rule 9).
 */
#include "disk.h"
#include "body.h"    /* serial_puts: the stated expiry */
#include "clock.h"   /* rtc_read + clock_epoch_seconds (the recording clock), rdtsc (the backstop) */

#define ATA_IO_BASE   0x1F0u
#define ATA_CTRL_BASE 0x3F6u

#define ATA_REG_DATA    (ATA_IO_BASE + 0)   /* 16-bit data port                       */
#define ATA_REG_ERROR   (ATA_IO_BASE + 1)
#define ATA_REG_SECCNT  (ATA_IO_BASE + 2)   /* sector count                           */
#define ATA_REG_LBA0    (ATA_IO_BASE + 3)   /* LBA bits 0..7                          */
#define ATA_REG_LBA1    (ATA_IO_BASE + 4)   /* LBA bits 8..15                         */
#define ATA_REG_LBA2    (ATA_IO_BASE + 5)   /* LBA bits 16..23                        */
#define ATA_REG_DRIVE   (ATA_IO_BASE + 6)   /* drive/head + LBA bits 24..27           */
#define ATA_REG_STATUS  (ATA_IO_BASE + 7)   /* status (read) / command (write)        */
#define ATA_REG_CMD     (ATA_IO_BASE + 7)

#define ATA_SR_BSY  0x80u   /* busy            */
#define ATA_SR_DRDY 0x40u   /* drive ready     */
#define ATA_SR_DRQ  0x08u   /* data request    */
#define ATA_SR_ERR  0x01u   /* error           */

#define ATA_CMD_READ_PIO   0x20u
#define ATA_CMD_WRITE_PIO  0x30u
#define ATA_CMD_CACHE_FLUSH 0xE7u

#define ATA_MASTER_LBA 0xE0u   /* master, LBA mode; low nibble carries LBA bits 24..27 */

/* ── THE WAIT: ABSENT AT ONCE, BUSY ON A TIME BOUND (C7-MAINT-LOST-RECORD-ROW-REPAIR; archi :5006 (3)) ──
 * A floating bus (status 0xFF) is a missing device and fails AT ONCE, exactly as before. A PRESENT device
 * that has not yet reached the awaited state (BSY set, as in all 53 measured expiries: status 0xC0/0xD0) is
 * waited for on a TIME bound, never a poll count: the old bound was 2,000,000 status reads and measured
 * 0.443-0.779 s depending on the host, while the device's busy window reached 2.10 s. The time is read from
 * the body's recording clock (the CMOS RTC, rtc_read + clock_epoch_seconds). It needs no set-up, so it is
 * live at the disk's first use in kmain, which probes the disk before clock_selfcheck brings up the timer;
 * no boot step moves. ATA_BUSY_BOUND_S is 10 s, about 4.8x the worst measured busy window: the busy time sits
 * below the guest and moves with host load the measurement did not span (mtr's headroom, plan §1; archi
 * :5009). Past the bound the expiry is a STATED failure (one serial line: the op, the wait, the sector, the
 * status, the seconds waited) and the op returns -1, which every caller propagates. A wait satisfied within
 * ATA_FAST_POLLS status reads never reads the clock. A clock that never advances is caught by a TSC backstop,
 * so a present device that never becomes ready still cannot hang the body. Revert: the one constant. */
#define ATA_BUSY_BOUND_S  10u          /* seconds a present device may stay busy before the stated failure  */
#define ATA_FAST_POLLS    65536u       /* status reads before the wait first consults the clock             */
#define ATA_CLOCK_EVERY   65536u       /* while timed: status reads between two clock reads                 */
#define ATA_TSC_BACKSTOP  (1ull << 40) /* TSC cycles: reached only by a clock that never advances           */
#define ATA_WAIT_EXPIRED  (-2)         /* ata_wait's answer for a present device still busy past the bound  */

/* the bound, exported so the boot's DISK: BUSY line names its seconds from this constant (archi :5088) */
const uint32_t ata_busy_bound_s = ATA_BUSY_BOUND_S;

#if !defined(SHELL_ON_STICK)   /* sw6_t2 */
/* ── PLANTS (L19; build.sh FAULT, never in a default build). The hold makes the status read report the
 * measured busy status (0xC0, BSY|DRDY) for ONE wait, until that wait expires; bodyfs.c / serve.c arm it
 * just before the op they target. PLANT_LRR_POLL_BOUND restores the pre-repair poll-count bound. */
#if defined(PLANT_LRR_BSY_HELD) || defined(PLANT_LRR_POLL_BOUND) || defined(PLANT_LRR_PERSIST_DISCARDED) \
    || defined(PLANT_LRR_FSYNC_FLUSH_FAILS) || defined(PLANT_LRR_FSYNC_ZERO)
#define LRR_HOLD_PLANT 1
volatile int g_ata_plant_hold;
#endif
#if defined(PLANT_LRR_POLL_BOUND)
#define ATA_OLD_SPIN 2000000u          /* the pre-repair bound: a poll count, not a time                   */
#endif

/* ── PLANTS (L19; build.sh FAULT, never in a default build) — C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE. Each
 * changes what ONE kind of wait reads, inside ata_wait, and holds no state. PLANT_LRF_FLUSH_ERR: every post-flush
 * status read reports ready WITH the error bit (0x51, DRDY|DSC|ERR) — a flush the device reports as failed.
 * PLANT_LRF_ERR_UNREAD: the same status with the ERR read removed from the non-DRQ branch (A1's red).
 * PLANT_LRF_PROBE_BSY: the probe's wait reads the measured busy status (0xC0) until the bound.
 * PLANT_LRF_PROBE_TWO_WAY: the same, with the busy answer collapsed back into absent (A2's red). */
#if defined(PLANT_LRF_FLUSH_ERR) || defined(PLANT_LRF_ERR_UNREAD)
#define LRF_FLUSH_ERR_PLANT 1
#endif
#if defined(PLANT_LRF_PROBE_BSY) || defined(PLANT_LRF_PROBE_TWO_WAY)
#define LRF_PROBE_BSY_PLANT 1
#endif

static inline void outb(uint16_t port, uint8_t val) {
    __asm__ volatile("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t r;
    __asm__ volatile("inb %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}
static inline uint16_t inw(uint16_t port) {
    uint16_t r;
    __asm__ volatile("inw %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}
static inline void outw(uint16_t port, uint16_t val) {
    __asm__ volatile("outw %0, %1" : : "a"(val), "Nd"(port));
}

/* A short delay after a command: read the alternate status register a few times (~400 ns). */
static void ata_delay400(void) {
    for (int i = 0; i < 4; i++) {
        (void)inb(ATA_CTRL_BASE);
    }
}

/* one status read (the plant hold, when armed, reports the measured busy status instead) */
static inline uint8_t ata_status(void) {
    uint8_t s = inb(ATA_REG_STATUS);
#ifdef LRR_HOLD_PLANT
    if (g_ata_plant_hold) { return 0xC0u; }
#endif
    return s;
}

/* the recording clock, in seconds (the CMOS RTC; live with no set-up) */
static uint64_t ata_clock_s(void) {
    struct wallclock w;
    rtc_read(&w);
    return clock_epoch_seconds(&w);
}

/* The STATED expiry: one serial line naming what expired. op is 'P' probe / 'R' read / 'W' write / 'F'
 * flush; post is 0 for the wait before the command, 1 for the wait after it. */
static void ata_state_expiry(char op, int post, uint32_t lba, uint8_t status, uint64_t secs, int stalled) {
    serial_puts("ATA: EXPIRED op=");
    serial_puts(op == 'P' ? "probe" : op == 'R' ? "read" : op == 'W' ? "write" : "flush");
    serial_puts(post ? " wait=post" : " wait=pre");
    serial_puts(" lba=0x");     serial_puthex32(lba);
    serial_puts(" status=0x");  serial_puthex32(status);
    serial_puts(" waited=0x");  serial_puthex32((uint32_t)secs);
    serial_puts("s bound=0x");  serial_puthex32(ATA_BUSY_BOUND_S);
    serial_puts(stalled ? "s (the clock did not advance: TSC backstop)" : "s");
    serial_puts(" -- a present device still busy past the time bound; the op fails and says so\n");
#ifdef LRR_HOLD_PLANT
    g_ata_plant_hold = 0;              /* the plant's hold lasts one wait */
#endif
}

/* The STATED device error (C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE): a wait that ends with the device's ERR
 * bit set is a FAILED command, not a completed one. One serial line: the op, the wait, the sector, the status and
 * the device's error register; the op returns -1, which every caller propagates, so a flush the device reports as
 * failed is never a durability barrier (archi :5006 (2), :5088). */
static void ata_state_error(char op, int post, uint32_t lba, uint8_t status) __attribute__((unused));
static void ata_state_error(char op, int post, uint32_t lba, uint8_t status) {
    uint8_t err = inb(ATA_REG_ERROR);
    serial_puts("ATA: ERROR op=");
    serial_puts(op == 'P' ? "probe" : op == 'R' ? "read" : op == 'W' ? "write" : "flush");
    serial_puts(post ? " wait=post" : " wait=pre");
    serial_puts(" lba=0x");     serial_puthex32(lba);
    serial_puts(" status=0x");  serial_puthex32(status);
    serial_puts(" error=0x");   serial_puthex32(err);
    serial_puts(" -- the device reports the command failed; the op fails and says so\n");
}

/* Wait for the awaited state: DRQ (data ready, after a read/write command) when want_drq, else DRDY
 * (before any command, and after a flush). 0 ready; -1 absent (floating bus, at once) or ERR (the device
 * reports the command failed: stated, at once, in both branches); ATA_WAIT_EXPIRED (-2) a present device
 * still busy past the time bound (stated). Every caller but the probe reads any non-zero as failure. */
static int ata_wait(int want_drq, char op, int post, uint32_t lba) {
#ifdef PLANT_LRR_POLL_BOUND
    /* the fault (A3's red): the pre-repair wait, bounded by a poll count and not by time. */
    uint64_t pt0 = ata_clock_s();
    for (uint32_t i = 0; i < ATA_OLD_SPIN; i++) {
        uint8_t s = ata_status();
        if (s == 0xFFu) { return -1; }
        if (want_drq && (s & ATA_SR_ERR)) { return -1; }
        if (!(s & ATA_SR_BSY) && (s & (want_drq ? ATA_SR_DRQ : ATA_SR_DRDY))) { return 0; }
    }
    ata_state_expiry(op, post, lba, 0xC0u, ata_clock_s() - pt0, 0);
    return -1;
#else
    uint64_t t0 = 0, c0 = 0;
    int timed = 0;
    uint32_t k = 0;                    /* status reads since the clock was last read */
    for (;;) {
        uint8_t s = ata_status();
#ifdef LRF_FLUSH_ERR_PLANT
        if (op == 'F' && post) { s = 0x51u; }      /* the plant: the flush completes with the device's error bit */
#endif
#ifdef LRF_PROBE_BSY_PLANT
        if (op == 'P') { s = 0xC0u; }              /* the plant: the probed device stays busy */
#endif
        if (s == 0xFFu) {
            return -1;                 /* floating bus — no drive: at once, as before */
        }
        if (want_drq) {
            if (s & ATA_SR_ERR) { ata_state_error(op, post, lba, s); return -1; }
            if (!(s & ATA_SR_BSY) && (s & ATA_SR_DRQ)) { return 0; }
        } else if (!(s & ATA_SR_BSY) && (s & ATA_SR_DRDY)) {
#ifndef PLANT_LRF_ERR_UNREAD
            if (s & ATA_SR_ERR) { ata_state_error(op, post, lba, s); return -1; }   /* ready WITH ERR: failed */
#endif
            return 0;
        }
        if (++k < (timed ? ATA_CLOCK_EVERY : ATA_FAST_POLLS)) { continue; }
        k = 0;
        uint64_t now = ata_clock_s();
        if (!timed) { t0 = now; c0 = rdtsc(); timed = 1; continue; }
        if (now < t0) { t0 = now; }    /* a clock stepped back restarts the count; it never shortens it */
        if (now - t0 > ATA_BUSY_BOUND_S) { ata_state_expiry(op, post, lba, s, now - t0, 0); return ATA_WAIT_EXPIRED; }
        if (rdtsc() - c0 > ATA_TSC_BACKSTOP) { ata_state_expiry(op, post, lba, s, now - t0, 1); return ATA_WAIT_EXPIRED; }
    }
#endif
}

/* The probe's three-way answer, recorded by ata_present (C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE). The body is
 * single-core and single-writer (disk.h), so the last probe's answer is the one its caller just asked for. */
static int g_ata_probe_answer = ATA_ABSENT;

int ata_present(void) {
    /* Select the primary master, let it settle, and read the status. A floating (absent) bus reads
     * 0xFF; a present qemu IDE disk reports a real status with DRDY. Observes a state we did not
     * create (§A19). The absent answer is AT ONCE, before any wait: the time bound is spent only on a
     * present device. Returns 1 iff the drive is present and ready (serve.c's lazy mount reads it so, as it
     * always has); the THREE-WAY answer is recorded for ata_probe (archi :5006 (3) reaching the verdict):
     * ATA_PRESENT ready; ATA_ABSENT a floating or empty bus (at once, as before), or a drive whose wait ends
     * with ERR (stated: no usable disk); ATA_BUSY a present drive still busy past the bound (stated), never
     * absent. */
    outb(ATA_REG_DRIVE, ATA_MASTER_LBA);
    ata_delay400();
    uint8_t s = inb(ATA_REG_STATUS);
    if (s == 0xFFu || s == 0x00u) {
        g_ata_probe_answer = ATA_ABSENT;
#ifndef PLANT_LRR_ABSENT_WAITS
        return 0;
#else
        /* the fault (A3's red): the absent device is waited for on the bound like a busy one. */
        uint64_t at0 = ata_clock_s();
        while (ata_clock_s() - at0 <= ATA_BUSY_BOUND_S) { (void)inb(ATA_REG_STATUS); }
        ata_state_expiry('P', 0, 0, s, ata_clock_s() - at0, 0);
        return 0;
#endif
    }
    int w = ata_wait(0, 'P', 0, 0);
#ifndef PLANT_LRF_PROBE_TWO_WAY
    g_ata_probe_answer = (w == 0) ? ATA_PRESENT : (w == ATA_WAIT_EXPIRED) ? ATA_BUSY : ATA_ABSENT;
#else
    g_ata_probe_answer = (w == 0) ? ATA_PRESENT : ATA_ABSENT;     /* the fault (A2's red): busy answered as absent */
#endif
    return (w == 0) ? 1 : 0;
}

/* The boot's disk verdict (kmain): probe once and answer ATA_PRESENT / ATA_ABSENT / ATA_BUSY. */
int ata_probe(void) {
    (void)ata_present();
    return g_ata_probe_answer;
}

static void ata_select_lba(uint32_t lba) {
    outb(ATA_REG_DRIVE, (uint8_t)(ATA_MASTER_LBA | ((lba >> 24) & 0x0Fu)));
    outb(ATA_REG_SECCNT, 1);
    outb(ATA_REG_LBA0, (uint8_t)(lba & 0xFFu));
    outb(ATA_REG_LBA1, (uint8_t)((lba >> 8) & 0xFFu));
    outb(ATA_REG_LBA2, (uint8_t)((lba >> 16) & 0xFFu));
}

int ata_read_sector(uint32_t lba, void *buf512) {
    if (ata_wait(0, 'R', 0, lba) != 0) {
        return -1;
    }
    ata_select_lba(lba);
    outb(ATA_REG_CMD, ATA_CMD_READ_PIO);
    if (ata_wait(1, 'R', 1, lba) != 0) {
        return -1;
    }
    uint16_t *w = (uint16_t *)buf512;
    for (int i = 0; i < 256; i++) {          /* 256 words = 512 bytes */
        w[i] = inw(ATA_REG_DATA);
    }
    ata_delay400();
    return 0;
}

int ata_write_sector(uint32_t lba, const void *buf512) {
    if (ata_wait(0, 'W', 0, lba) != 0) {
        return -1;
    }
    ata_select_lba(lba);
    outb(ATA_REG_CMD, ATA_CMD_WRITE_PIO);
    if (ata_wait(1, 'W', 1, lba) != 0) {
        return -1;
    }
    const uint16_t *w = (const uint16_t *)buf512;
    for (int i = 0; i < 256; i++) {
        outw(ATA_REG_DATA, w[i]);
    }
    ata_delay400();
    return 0;
}

int ata_flush(void) {
    /* The durability barrier: ATA CACHE FLUSH makes the written sectors durable — the metal form of
     * the record pen's fdatasync and the atomic-write-once's dir fsync. A wait that expired is NOT a
     * barrier: -1 then, and every caller checks it (archi :5006 (2)). Nor is a flush that completes with the
     * device's error bit set: -1, stated (C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE). */
    if (ata_wait(0, 'F', 0, 0) != 0) {
        return -1;
    }
    outb(ATA_REG_CMD, ATA_CMD_CACHE_FLUSH);
    return (ata_wait(0, 'F', 1, 0) == 0) ? 0 : -1;    /* ERR (the device reports the flush failed) or expiry: -1 */
}

/* ── C8 P19b (i) — IDENTIFY DEVICE (0xEC): read-only, data-in only (disk.h; archi :5253) ─────────────
 * Mirrors ata_present's own drive-select + absent check exactly (outb the drive/head register, delay,
 * read status; 0xFF/0x00 is absent, at once), then waits for DRDY (as every other command does) before
 * issuing IDENTIFY and waits for DRQ (as ata_read_sector does) before the 256-word data-in transfer. No
 * write, no flush; ata_present / ata_probe / ata_read_sector / ata_write_sector / ata_flush, ata_wait and
 * the wait bounds are UNCHANGED — this reuses them exactly as ata_read_sector does, adding no new state
 * machine. Failure at any step (absent, not-ready, ERR, expired) zeroes *t and returns 0 — never a
 * fabricated value (L19; stop (d)). */
#define ATA_CMD_IDENTIFY 0xECu
#define ATA_LBA48_SUPPORTED_BIT (1u << 10)   /* IDENTIFY word 83, bit 10: the drive supports LBA48 */

/* Un-swap n ATA string words (each word holds two ASCII bytes, HIGH byte first — the ATA string byte
 * order) into dst[0 .. 2n), then trim trailing spaces and nul-terminate. dst must hold >= 2n+1 bytes.
 * PLANT_P19B_NO_UNSWAP (A4c, L19): the fault — the byte order within each word is left AS THE DRIVE
 * SENT IT (low byte first), so the string reads garbled and disagrees with the configured identity;
 * A1's read-back-equals-configured check reds on this real divergence. */
static void ata_unswap_string(const uint16_t *words, int n, char *dst) {
    int p = 0;
    for (int i = 0; i < n; i++) {
#ifndef PLANT_P19B_NO_UNSWAP
        dst[p++] = (char)((words[i] >> 8) & 0xFFu);
        dst[p++] = (char)(words[i] & 0xFFu);
#else
        dst[p++] = (char)(words[i] & 0xFFu);
        dst[p++] = (char)((words[i] >> 8) & 0xFFu);
#endif
    }
    while (p > 0 && dst[p - 1] == ' ') { p--; }
    dst[p] = '\0';
}

int ata_identify(struct ata_traits *t) {
    for (uint32_t i = 0; i < sizeof(*t); i++) { ((uint8_t *)t)[i] = 0; }
#ifdef PLANT_P19B_SKIP_IDENTIFY
    /* the fault (A4a, L19): IDENTIFY is never issued — the traits stay zeroed (no serial), so a check
     * that expects the configured identity finds it absent and reds. */
    return 0;
#endif
#ifdef PLANT_P19B_PHANTOM_SERIAL
    /* the fault (A4b, L19): a serial FABRICATED without ever reading the drive — real, and it disagrees
     * with the configured identity (never the drive's own QEMU_HARDDISK/configured serial), so the check
     * that compares the recorded identity to the configured one reds on the real divergence. */
    t->valid = 1;
    { const char *phantom = "PHANTOM-NOT-READ"; int i = 0; while (phantom[i]) { t->serial[i] = phantom[i]; i++; } t->serial[i] = '\0'; }
    { const char *pm = "PHANTOM MODEL"; int i = 0; while (pm[i]) { t->model[i] = pm[i]; i++; } t->model[i] = '\0'; }
    t->sectors = 1;
    return 1;
#endif
    outb(ATA_REG_DRIVE, ATA_MASTER_LBA);
    ata_delay400();
    uint8_t s = inb(ATA_REG_STATUS);
    if (s == 0xFFu || s == 0x00u) {
        return 0;                              /* no drive: absent, at once (mirrors ata_present) */
    }
    if (ata_wait(0, 'R', 0, 0) != 0) {
        return 0;                              /* not ready before the command (ERR / expired)    */
    }
    outb(ATA_REG_CMD, ATA_CMD_IDENTIFY);
    if (ata_wait(1, 'R', 1, 0) != 0) {
        return 0;                              /* DRQ never arrived (ERR / expired): no traits     */
    }
    uint16_t w[256];
    for (int i = 0; i < 256; i++) {
        w[i] = inw(ATA_REG_DATA);
    }
    ata_delay400();

    ata_unswap_string(&w[27], 20, t->model);
    ata_unswap_string(&w[10], 10, t->serial);

    int lba48 = (w[83] & ATA_LBA48_SUPPORTED_BIT) != 0;
    if (lba48) {
        t->sectors = ((uint64_t)w[100]) | ((uint64_t)w[101] << 16)
                   | ((uint64_t)w[102] << 32) | ((uint64_t)w[103] << 48);
    } else {
        t->sectors = ((uint64_t)w[60]) | ((uint64_t)w[61] << 16);
    }

    /* WWN words are MSB-word-first (word 108 the TOP 16 bits), the opposite order from the LBA48
     * sector words above (word 100 the BOTTOM 16 bits) — an ATA convention, driven against a real
     * boot: a qemu-configured wwn=0x5000c500a1b2c3d4 read back reversed under the LBA-style
     * combination and matched only word-for-word in this order (planning/evidence). */
    uint64_t wwn = ((uint64_t)w[108] << 48) | ((uint64_t)w[109] << 32)
                 | ((uint64_t)w[110] << 16) | ((uint64_t)w[111]);
    t->has_wwn = (wwn != 0);
    t->wwn = wwn;
    t->valid = 1;
    return 1;
}
#else   /* sw6_t2 */
/* sw6_t2 BEGIN: THE RECORD DISK IN MEMORY, under the shell's define ONLY ─────────────────────────────────────────────
 * No function of this file does a port act under this define (the device code stands under the #else below). The two
 * sector functions answer from a memory image of the body's own disk form, carried as a module and found by its
 * magic BODYFS02 in kmain.c's module scan (g_recdisk_module_phys / g_recdisk_module_len, 0/0 when none is carried).
 * The image's pages are written in place through the direct map. Its size is its header's total_sectors, held to the
 * module's own length; a sector beyond either answers -1, as the device answers for a sector past its end. With no
 * image every function answers as the absent case does. ata_present answers 1 for the store's file acts (serve.c's
 * lazy mount); ata_probe, the boot's verdict on a DEVICE, answers ATA_ABSENT always, so the start stays decided
 * against the carried segment and the boot facts keep "no block device" (archi :11073 (a), (b)). */
static uint8_t *g_img_base;          /* the image's first byte, through the direct map; 0 with no image */
static uint32_t g_img_sectors;       /* its size in sectors; 0 with no image */
static int g_img_looked;

static void ata_image_look(void) {
    if (g_img_looked) { return; }
    g_img_looked = 1;
    if (g_recdisk_module_phys == 0 || g_recdisk_module_len < SECTOR_SIZE) { return; }
    uint8_t *b = (uint8_t *)phys_to_virt(g_recdisk_module_phys);
    const struct bfs_super *sb = (const struct bfs_super *)b;
    uint64_t held = g_recdisk_module_len / SECTOR_SIZE;      /* the sectors the module's own length holds */
    uint64_t want = sb->total_sectors;                        /* the sectors its header names */
    uint64_t n = (want < held) ? want : held;
    if (n == 0 || n > 0xFFFFFFFFull) { return; }
    g_img_base = b;
    g_img_sectors = (uint32_t)n;
}

uint32_t ata_image_sectors(void) {
    ata_image_look();
    return g_img_sectors;
}

int ata_present(void) {
    ata_image_look();
    return g_img_sectors != 0;
}

int ata_probe(void) {
    return ATA_ABSENT;
}

int ata_read_sector(uint32_t lba, void *buf512) {
    ata_image_look();
    if (g_img_base == 0 || lba >= g_img_sectors) { return -1; }
    const uint8_t *s = g_img_base + (uint64_t)lba * SECTOR_SIZE;
    uint8_t *d = (uint8_t *)buf512;
    for (uint32_t i = 0; i < SECTOR_SIZE; i++) { d[i] = s[i]; }
    return 0;
}

int ata_write_sector(uint32_t lba, const void *buf512) {
    ata_image_look();
    if (g_img_base == 0 || lba >= g_img_sectors) { return -1; }
    uint8_t *d = g_img_base + (uint64_t)lba * SECTOR_SIZE;
    const uint8_t *s = (const uint8_t *)buf512;
    for (uint32_t i = 0; i < SECTOR_SIZE; i++) { d[i] = s[i]; }
    return 0;
}

int ata_flush(void) {
    ata_image_look();
    return (g_img_base != 0) ? 0 : -1;       /* memory has nothing to make durable */
}

int ata_identify(struct ata_traits *t) {
    for (uint32_t i = 0; i < sizeof(*t); i++) { ((uint8_t *)t)[i] = 0; }
    return 0;                                /* no device: the traits stay zeroed, as on a bus with none */
}
/* sw6_t2 END */

#endif   /* sw6_t2 */
