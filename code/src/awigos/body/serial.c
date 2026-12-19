/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the polled serial line (C7 P3b-1; the spike's Q-D surface, carried in).
 *
 * A polled 16550 UART on COM1 (0x3F8): init, then putc spins on the line-status THR-empty bit
 * and writes one byte. Output only — the body announces, it does not read. This is the whole
 * I/O surface the slice needs (~30 lines), and it is what carries the memory result and the
 * twelve rows' digest onto the serial line the nested qemu captures.
 */
#include "body.h"

#define COM1 0x3F8

static inline void outb(uint16_t port, uint8_t val) {
    __asm__ volatile("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t r;
    __asm__ volatile("inb %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}

void serial_init(void) {
    outb(COM1 + 1, 0x00);   /* disable interrupts                     */
    outb(COM1 + 3, 0x80);   /* DLAB: set baud divisor                 */
    outb(COM1 + 0, 0x03);   /* divisor low  (0x0003 -> 38400 baud)    */
    outb(COM1 + 1, 0x00);   /* divisor high                           */
    outb(COM1 + 3, 0x03);   /* 8 bits, no parity, one stop bit        */
    outb(COM1 + 2, 0xC7);   /* enable FIFO, clear, 14-byte threshold  */
    outb(COM1 + 4, 0x0B);   /* RTS/DSR set                            */
}

static int thr_empty(void) {
    return inb(COM1 + 5) & 0x20;   /* line status: transmit-holding-register empty */
}

/* sh1_s3b BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE HOLD OF THE SITTING (AWIG-SH1 S3B), under the build define SHELL_ON_STICK only. Its state is these four words of serial.c (no other object holds it): the hold, the pass, and the counts of held line ends and held bytes.
 * While the hold is on and the pass is off, serial_putc sends the byte neither to COM1 nor to the screen: it counts it. The program's own write loops (serve.c) turn the pass on around their bytes. The hold's end prints ONE line. */
#if defined(SHELL_ON_STICK)
static volatile uint32_t g_sh1_s3b_hold;
static volatile uint32_t g_sh1_s3b_pass;
static volatile uint32_t g_sh1_s3b_lines;
static volatile uint32_t g_sh1_s3b_bytes;

void sh1_s3b_hold_begin(void) {
    g_sh1_s3b_lines = 0; g_sh1_s3b_bytes = 0; g_sh1_s3b_pass = 0;
#if !defined(PLANT_SH1_S3B_NO_HOLD)      /* the lab plant: the hold is not begun, so the box's and the body's lines reach the line and the screen inside the window */
    g_sh1_s3b_hold = 1;
#endif
}

void sh1_s3b_pass(int on) {
    g_sh1_s3b_pass = on ? 1u : 0u;
#if defined(PLANT_SH1_S3B_FAULT_IN_WINDOW)   /* the lab plant: at the first pass off after the box has printed (a held byte stands) a ring-0 exception stands inside the window (the hold's end in idt.c must print the count first, and the count is above 0) */
    if (!on && g_sh1_s3b_bytes > 0) { __asm__ volatile("ud2"); }
#endif
}

void sh1_s3b_hold_end(void) {
    if (!g_sh1_s3b_hold) { return; }          /* the hold was not on (or this is the second call of a run that ended once): nothing is printed */
    g_sh1_s3b_hold = 0; g_sh1_s3b_pass = 0;
    serial_puts("SITTING-HELD: lines=0x"); serial_puthex32(g_sh1_s3b_lines);
    serial_puts(" bytes=0x");              serial_puthex32(g_sh1_s3b_bytes);
    serial_puts("\n");
}
#endif
/* sh1_s3b END */

void serial_putc(char c) {
#if defined(SHELL_ON_STICK)                                          /* sh1_s3b */
    if (g_sh1_s3b_hold && !g_sh1_s3b_pass) {                         /* sh1_s3b */
        g_sh1_s3b_bytes++;                                           /* sh1_s3b */
        if (c == '\n') { g_sh1_s3b_lines++; }                        /* sh1_s3b */
        return;                                                      /* sh1_s3b */
    }                                                                /* sh1_s3b */
#endif                                                               /* sh1_s3b */
    while (!thr_empty()) { }
    outb(COM1, (uint8_t)c);
    /* C9 P2b — THE ONE CHOKE POINT: the same byte is mirrored to the screen console AFTER it has gone
     * to COM1, so the COM1 stream is identical, in order and count, with or without a screen. */
    console_putc(c);
}

void serial_puts(const char *s) {
    while (*s) {
        if (*s == '\n') {
            serial_putc('\r');   /* CRLF, so a terminal renders each line cleanly */
        }
        serial_putc(*s++);
    }
}

void serial_puthex32(uint32_t v) {
    static const char hex[] = "0123456789abcdef";
    for (int i = 7; i >= 0; i--) {
        serial_putc(hex[(v >> (i * 4)) & 0xF]);
    }
}

void serial_puthex64(uint64_t v) {
    static const char hex[] = "0123456789abcdef";
    for (int i = 15; i >= 0; i--) {
        serial_putc(hex[(v >> (i * 4)) & 0xF]);
    }
}
