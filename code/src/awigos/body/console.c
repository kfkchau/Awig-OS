/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the screen console (C9 P2b; archi :6045, countersign :6060).
 *
 * The body's whole output is the COM1 byte stream (serial.c). This console MIRRORS that stream onto the
 * screen the loader describes in the multiboot1 info block (flags bit 12), so a person at the machine
 * sees the boot and its verdict. serial_putc sends each byte to COM1 FIRST and then hands it here; nothing
 * here writes to COM1, so the COM1 stream is unchanged (the unit's law, §2.3).
 *
 * THREE SHAPES, read from the info block, never guessed:
 *   - EGA text (type 2): 16-bit cells (attribute << 8 | character) in the text buffer the loader names.
 *     The body continues from the hardware cursor the loader left (CRTC registers 0x0E/0x0F), so the
 *     loader's own lines stay on the screen above the body's.
 *   - RGB linear framebuffer (type 1): each character is drawn from the GLYPH TABLE below into an 8x16
 *     cell. The surface is cleared when the body takes it (the firmware's pixels are not text the body
 *     can continue). The bytes mirrored before vmm_init has mapped the framebuffer are kept (1 KiB) and
 *     drawn the moment it is reachable (console_paging_ready); a framebuffer above the direct map is
 *     reached through the boot scaffold's abandoned page directory (vmm.c), so no frame is taken.
 *   - anything else (no bit 12, an indexed palette, an unsupported depth): the console stays OFF and
 *     writes to the screen not at all.
 * Bytes: 0x20-0x7E are drawn; CR returns to column 0; LF moves to the next line at column 0; TAB moves to
 * the next multiple of 8; every other byte is not drawn. A full line wraps; at the last row the screen
 * jump-scrolls up by half its rows.
 *
 * THE GLYPH TABLE is AUTHORED IN THIS TREE (no font file read or copied; design/69 rule 1 is not engaged):
 * printable ASCII 0x20-0x7E, seven rows of five dots each (bit 4 is the leftmost dot), drawn one dot wide
 * and two tall at (1, 1) inside an 8x16 cell. The host's screen check (tests/test_c9_p2b_boot_on_the_screen.py) parses THIS table to decode the
 * framebuffer it reads back, so the drawing and the reading share one table.
 *
 * PLANTS (L19 — a check that cannot fail is not a check):
 *   PLANT_SCREEN_ECHO_TO_SERIAL  the console path writes ONE extra byte to COM1 (the first mirrored byte
 *                                of the boot, again) -> the serial comparison of A1 reds.
 *   PLANT_SCREEN_DROP_LINE       the line beginning "ROWS-COUNT" is not drawn on the screen (COM1 still
 *                                carries it) -> the decoded screen no longer equals the serial tail (A2).
 */
#include "body.h"

#define CON_OFF 0
#define CON_EGA 1
#define CON_RGB 2

#define CELL_W  8
#define CELL_H  16
#define GLYPH_W 5
#define GLYPH_H 7
#define EGA_ATTR 0x07u      /* light grey on black */

static inline void con_outb(uint16_t port, uint8_t val) {
    __asm__ volatile("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t con_inb(uint16_t port) {
    uint8_t r;
    __asm__ volatile("inb %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}

/* ── THE GLYPH TABLE: 0x20 .. 0x7E, seven rows of five dots (1 lit, bit 4 leftmost). Authored here. ── */
static const uint8_t GLYPHS[95][GLYPH_H] = {
    /* 0x20 ' ' */ {0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000},
    /* 0x21 '!' */ {0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00000, 0b00100},
    /* 0x22 '"' */ {0b01010, 0b01010, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000},
    /* 0x23 '#' */ {0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010},
    /* 0x24 '$' */ {0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100},
    /* 0x25 '%' */ {0b11000, 0b11001, 0b00010, 0b00100, 0b01000, 0b10011, 0b00011},
    /* 0x26 '&' */ {0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101},
    /* 0x27 ''' */ {0b00100, 0b00100, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000},
    /* 0x28 '(' */ {0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010},
    /* 0x29 ')' */ {0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000},
    /* 0x2A '*' */ {0b00000, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0b00000},
    /* 0x2B '+' */ {0b00000, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0b00000},
    /* 0x2C ',' */ {0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b00100, 0b01000},
    /* 0x2D '-' */ {0b00000, 0b00000, 0b00000, 0b11111, 0b00000, 0b00000, 0b00000},
    /* 0x2E '.' */ {0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b01100, 0b01100},
    /* 0x2F '/' */ {0b00000, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b00000},
    /* 0x30 '0' */ {0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110},
    /* 0x31 '1' */ {0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110},
    /* 0x32 '2' */ {0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111},
    /* 0x33 '3' */ {0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110},
    /* 0x34 '4' */ {0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010},
    /* 0x35 '5' */ {0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110},
    /* 0x36 '6' */ {0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110},
    /* 0x37 '7' */ {0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000},
    /* 0x38 '8' */ {0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110},
    /* 0x39 '9' */ {0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100},
    /* 0x3A ':' */ {0b00000, 0b01100, 0b01100, 0b00000, 0b01100, 0b01100, 0b00000},
    /* 0x3B ';' */ {0b00000, 0b01100, 0b01100, 0b00000, 0b01100, 0b00100, 0b01000},
    /* 0x3C '<' */ {0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010},
    /* 0x3D '=' */ {0b00000, 0b00000, 0b11111, 0b00000, 0b11111, 0b00000, 0b00000},
    /* 0x3E '>' */ {0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000},
    /* 0x3F '?' */ {0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b00000, 0b00100},
    /* 0x40 '@' */ {0b01110, 0b10001, 0b00001, 0b01101, 0b10101, 0b10101, 0b01110},
    /* 0x41 'A' */ {0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001},
    /* 0x42 'B' */ {0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110},
    /* 0x43 'C' */ {0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110},
    /* 0x44 'D' */ {0b11100, 0b10010, 0b10001, 0b10001, 0b10001, 0b10010, 0b11100},
    /* 0x45 'E' */ {0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111},
    /* 0x46 'F' */ {0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000},
    /* 0x47 'G' */ {0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111},
    /* 0x48 'H' */ {0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001},
    /* 0x49 'I' */ {0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110},
    /* 0x4A 'J' */ {0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100},
    /* 0x4B 'K' */ {0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001},
    /* 0x4C 'L' */ {0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111},
    /* 0x4D 'M' */ {0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001},
    /* 0x4E 'N' */ {0b10001, 0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001},
    /* 0x4F 'O' */ {0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110},
    /* 0x50 'P' */ {0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000},
    /* 0x51 'Q' */ {0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101},
    /* 0x52 'R' */ {0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001},
    /* 0x53 'S' */ {0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110},
    /* 0x54 'T' */ {0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100},
    /* 0x55 'U' */ {0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110},
    /* 0x56 'V' */ {0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100},
    /* 0x57 'W' */ {0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010},
    /* 0x58 'X' */ {0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001},
    /* 0x59 'Y' */ {0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100},
    /* 0x5A 'Z' */ {0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111},
    /* 0x5B '[' */ {0b01110, 0b01000, 0b01000, 0b01000, 0b01000, 0b01000, 0b01110},
    /* 0x5C '\' */ {0b00000, 0b10000, 0b01000, 0b00100, 0b00010, 0b00001, 0b00000},
    /* 0x5D ']' */ {0b01110, 0b00010, 0b00010, 0b00010, 0b00010, 0b00010, 0b01110},
    /* 0x5E '^' */ {0b00100, 0b01010, 0b10001, 0b00000, 0b00000, 0b00000, 0b00000},
    /* 0x5F '_' */ {0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b11111},
    /* 0x60 '`' */ {0b01000, 0b00100, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000},
    /* 0x61 'a' */ {0b00000, 0b00000, 0b01110, 0b00001, 0b01111, 0b10001, 0b01111},
    /* 0x62 'b' */ {0b10000, 0b10000, 0b10110, 0b11001, 0b10001, 0b10001, 0b11110},
    /* 0x63 'c' */ {0b00000, 0b00000, 0b01110, 0b10000, 0b10000, 0b10001, 0b01110},
    /* 0x64 'd' */ {0b00001, 0b00001, 0b01101, 0b10011, 0b10001, 0b10001, 0b01111},
    /* 0x65 'e' */ {0b00000, 0b00000, 0b01110, 0b10001, 0b11111, 0b10000, 0b01110},
    /* 0x66 'f' */ {0b00110, 0b01001, 0b01000, 0b11100, 0b01000, 0b01000, 0b01000},
    /* 0x67 'g' */ {0b00000, 0b01111, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110},
    /* 0x68 'h' */ {0b10000, 0b10000, 0b10110, 0b11001, 0b10001, 0b10001, 0b10001},
    /* 0x69 'i' */ {0b00100, 0b00000, 0b01100, 0b00100, 0b00100, 0b00100, 0b01110},
    /* 0x6A 'j' */ {0b00010, 0b00000, 0b00110, 0b00010, 0b00010, 0b10010, 0b01100},
    /* 0x6B 'k' */ {0b10000, 0b10000, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010},
    /* 0x6C 'l' */ {0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110},
    /* 0x6D 'm' */ {0b00000, 0b00000, 0b11010, 0b10101, 0b10101, 0b10001, 0b10001},
    /* 0x6E 'n' */ {0b00000, 0b00000, 0b10110, 0b11001, 0b10001, 0b10001, 0b10001},
    /* 0x6F 'o' */ {0b00000, 0b00000, 0b01110, 0b10001, 0b10001, 0b10001, 0b01110},
    /* 0x70 'p' */ {0b00000, 0b00000, 0b11110, 0b10001, 0b11110, 0b10000, 0b10000},
    /* 0x71 'q' */ {0b00000, 0b00000, 0b01101, 0b10011, 0b01111, 0b00001, 0b00001},
    /* 0x72 'r' */ {0b00000, 0b00000, 0b10110, 0b11001, 0b10000, 0b10000, 0b10000},
    /* 0x73 's' */ {0b00000, 0b00000, 0b01110, 0b10000, 0b01110, 0b00001, 0b11110},
    /* 0x74 't' */ {0b01000, 0b01000, 0b11100, 0b01000, 0b01000, 0b01001, 0b00110},
    /* 0x75 'u' */ {0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b10011, 0b01101},
    /* 0x76 'v' */ {0b00000, 0b00000, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100},
    /* 0x77 'w' */ {0b00000, 0b00000, 0b10001, 0b10001, 0b10101, 0b10101, 0b01010},
    /* 0x78 'x' */ {0b00000, 0b00000, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001},
    /* 0x79 'y' */ {0b00000, 0b00000, 0b10001, 0b10001, 0b01111, 0b00001, 0b01110},
    /* 0x7A 'z' */ {0b00000, 0b00000, 0b11111, 0b00010, 0b00100, 0b01000, 0b11111},
    /* 0x7B '{' */ {0b00010, 0b00100, 0b00100, 0b01000, 0b00100, 0b00100, 0b00010},
    /* 0x7C '|' */ {0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100},
    /* 0x7D '}' */ {0b01000, 0b00100, 0b00100, 0b00010, 0b00100, 0b00100, 0b01000},
    /* 0x7E '~' */ {0b00000, 0b00000, 0b01000, 0b10101, 0b00010, 0b00000, 0b00000},
};

/* ── the console's state ── */
#define EARLY_MAX 1024u                    /* RGB: bytes kept until the framebuffer is reachable          */
static int g_mode = CON_OFF;
static uint32_t g_cols, g_rows, g_col, g_row;
static uint64_t g_fb_phys, g_fb_len;
static uint32_t g_pitch, g_bypp, g_fg;
static volatile uint16_t *g_text;          /* EGA: the text buffer                                        */
static volatile uint8_t *g_fb;             /* RGB: the pixels, 0 until reachable (console_paging_ready)   */
static char g_early[EARLY_MAX];            /* RGB: the bytes mirrored before the framebuffer is reachable */
static uint32_t g_early_n;

#ifdef PLANT_SCREEN_ECHO_TO_SERIAL
static int g_plant_echoed;
#endif
#ifdef PLANT_SCREEN_DROP_LINE
static const char PLANT_DROP_PREFIX[] = "ROWS-COUNT";
static uint32_t g_plant_held;              /* how many prefix bytes are held back at the line start */
static int g_plant_dropping;
#endif

static uint32_t mask_bits(uint8_t pos, uint8_t size) {
    if (size == 0 || size >= 32 || pos >= 32) { return 0; }
    return ((1u << size) - 1u) << pos;
}

void console_init(uint32_t magic, const struct mb_info *mbi) {
    g_mode = CON_OFF;
    if (magic != MULTIBOOT_BOOTLOADER_MAGIC || !(mbi->flags & MB_FLAG_FRAMEBUFFER)) {
        return;                                       /* no screen described: write to it not at all */
    }
    g_fb_phys = mbi->framebuffer_addr;
    g_pitch   = mbi->framebuffer_pitch;
    if (mbi->framebuffer_type == MB_FB_TYPE_EGA_TEXT) {
        g_cols = mbi->framebuffer_width;
        g_rows = mbi->framebuffer_height;
        if (g_cols == 0 || g_rows == 0 || g_pitch < g_cols * 2 || g_fb_phys + (uint64_t)g_pitch * g_rows > CANONICAL_BASE) {
            return;
        }
        g_text = (volatile uint16_t *)(uintptr_t)g_fb_phys;   /* the low identity map (scaffold, then retained) */
        /* continue where the loader's own lines ended: the hardware cursor (CRTC 0x0E high, 0x0F low). */
        con_outb(0x3D4, 0x0E);
        uint32_t pos = (uint32_t)con_inb(0x3D5) << 8;
        con_outb(0x3D4, 0x0F);
        pos |= con_inb(0x3D5);
        if (pos >= g_cols * g_rows) { pos = 0; }
        g_row = pos / g_cols;
        g_col = pos % g_cols;
        g_mode = CON_EGA;
        return;
    }
    if (mbi->framebuffer_type == MB_FB_TYPE_RGB) {
        uint32_t bpp = mbi->framebuffer_bpp, w = mbi->framebuffer_width, h = mbi->framebuffer_height;
        g_bypp = (bpp + 7u) / 8u;
        if (bpp < 15 || bpp > 32 || w < CELL_W || h < CELL_H || g_pitch < w * g_bypp) { return; }
        g_cols = w / CELL_W;
        g_rows = h / CELL_H;
        g_fb_len = (uint64_t)g_pitch * h;
        g_fg = mask_bits(mbi->fb_red_pos, mbi->fb_red_size) | mask_bits(mbi->fb_green_pos, mbi->fb_green_size)
             | mask_bits(mbi->fb_blue_pos, mbi->fb_blue_size);
        if (g_fg == 0) { g_fg = 0xFFFFFFFFu; }
        g_row = g_col = 0;
        g_mode = CON_RGB;                             /* drawn once reachable (console_paging_ready) */
    }
}

/* ── RGB drawing: glyph dot (gy, gx) lights pixels (1 + gx, 1 + 2gy) and (1 + gx, 2 + 2gy) of the cell ── */
static void draw_cell(uint32_t row, uint32_t col, unsigned u) {
    const uint8_t *g = GLYPHS[(u >= 0x20 && u <= 0x7E) ? u - 0x20 : 0];
    volatile uint8_t *cell = g_fb + (uint64_t)row * CELL_H * g_pitch + (uint64_t)col * CELL_W * g_bypp;
    for (uint32_t y = 0; y < CELL_H; y++) {
        uint32_t gy = (y - 1u) / 2u;                  /* y == 0 wraps high: no glyph row */
        uint32_t bits = (y >= 1u && gy < GLYPH_H) ? ((uint32_t)g[gy] << 2) : 0u;   /* bit 6 = pixel 1 */
        volatile uint8_t *p = cell + (uint64_t)y * g_pitch;
        for (uint32_t x = 0; x < CELL_W; x++) {
            uint32_t v = ((bits >> (CELL_W - 1u - x)) & 1u) ? g_fg : 0u;
            if (g_bypp == 4) { *(volatile uint32_t *)p = v; p += 4; continue; }   /* one store per pixel */
            for (uint32_t b = 0; b < g_bypp; b++) { *p++ = (uint8_t)(v >> (8u * b)); }
        }
    }
}

static void fb_move(volatile uint8_t *dst, volatile uint8_t *src, uint64_t n) {   /* n % 8 == 0 */
    uint64_t q = n / 8;
    if (src) {
        __asm__ volatile("rep movsq" : "+D"(dst), "+S"(src), "+c"(q) : : "memory");
    } else {
        __asm__ volatile("rep stosq" : "+D"(dst), "+c"(q) : "a"(0ull) : "memory");
    }
}

static void ega_cursor(void) {
    uint32_t pos = g_row * g_cols + g_col;
    con_outb(0x3D4, 0x0F);
    con_outb(0x3D5, (uint8_t)pos);
    con_outb(0x3D4, 0x0E);
    con_outb(0x3D5, (uint8_t)(pos >> 8));
}

/* JUMP SCROLL: at the last row the screen moves up by HALF its rows at once (at least one), so the last
 * lines stay in view and a scroll's copy is paid once per half screen, not once per line (a full-screen
 * pixel copy per line cost the emulated boot ~50% more time, measured: R1-A1-times.json). */
static void new_line(void) {
    g_col = 0;
    if (g_row + 1 < g_rows) { g_row++; return; }
    uint32_t j = g_rows / 2 ? g_rows / 2 : 1, keep = g_rows - j;
    if (g_mode == CON_EGA) {
        uint32_t stride = g_pitch / 2;
        for (uint32_t i = 0; i < keep * stride; i++) { g_text[i] = g_text[i + j * stride]; }
        for (uint32_t i = keep * stride; i < g_rows * stride; i++) { g_text[i] = (uint16_t)((EGA_ATTR << 8) | ' '); }
    } else {
        uint64_t rb = (uint64_t)CELL_H * g_pitch;
        fb_move(g_fb, g_fb + rb * j, (rb * keep) & ~7ull);
        fb_move(g_fb + rb * keep, 0, (rb * j) & ~7ull);
    }
    g_row = keep;
}

static void console_emit(char c) {
    unsigned u = (unsigned char)c;
    if (c == '\r' || c == '\n') {
        if (c == '\n') { new_line(); } else { g_col = 0; }
        if (g_mode == CON_EGA) { ega_cursor(); }
        return;
    }
    if (c == '\t') {
        do { console_emit(' '); } while ((g_col % 8) != 0 && g_col < g_cols);
        return;
    }
    if (u < 0x20 || u > 0x7E) { return; }             /* any other byte is not drawn */
    if (g_col >= g_cols) { new_line(); }
    if (g_mode == CON_EGA) {
        g_text[g_row * (g_pitch / 2) + g_col] = (uint16_t)((EGA_ATTR << 8) | u);
    } else {
        draw_cell(g_row, g_col, u);
    }
    g_col++;
}

/* vmm_init calls this once the body's own tables are live: the EGA buffer moves onto the direct map (shared
 * by every map), and the RGB framebuffer is mapped, cleared, and given the bytes mirrored so far. */
void console_paging_ready(void) {
    if (g_mode == CON_EGA) {
        g_text = (volatile uint16_t *)phys_to_virt(g_fb_phys);
        return;
    }
    if (g_mode != CON_RGB) { return; }
    if (vmm_map_high_range(g_fb_phys, g_fb_len) != 0) {
        g_mode = CON_OFF;                             /* unreachable: write to the screen not at all */
        return;
    }
    g_fb = (volatile uint8_t *)phys_to_virt(g_fb_phys);
    fb_move(g_fb, 0, g_fb_len & ~7ull);
    for (uint32_t i = 0; i < g_early_n; i++) { console_emit(g_early[i]); }
}

static void console_mirror(char c) {
    if (g_mode == CON_RGB && !g_fb) {                 /* not reachable yet: keep the byte for the repaint */
        if (g_early_n < EARLY_MAX) { g_early[g_early_n++] = c; }
        return;
    }
    console_emit(c);
}

void console_putc(char c) {
#ifdef PLANT_SCREEN_ECHO_TO_SERIAL
    /* PLANT (L19): the console path writes one extra byte to COM1 -> A1's serial comparison reds. */
    if (!g_plant_echoed) {
        g_plant_echoed = 1;
        while (!(con_inb(0x3F8 + 5) & 0x20)) { }
        con_outb(0x3F8, (uint8_t)c);
    }
#endif
    if (g_mode == CON_OFF) { return; }
#ifdef PLANT_SCREEN_DROP_LINE
    /* PLANT (L19): the line beginning PLANT_DROP_PREFIX is not drawn (COM1 still carries it) -> A2 reds.
     * Bytes at a line start that match the prefix are held back; a mismatch releases them. */
    if (g_plant_dropping) {
        if (c == '\n') { g_plant_dropping = 0; }
        return;
    }
    if (g_col == 0 && c == PLANT_DROP_PREFIX[g_plant_held]) {
        if (PLANT_DROP_PREFIX[++g_plant_held] == '\0') { g_plant_dropping = 1; g_plant_held = 0; }
        return;
    }
    for (uint32_t i = 0; i < g_plant_held; i++) { console_mirror(PLANT_DROP_PREFIX[i]); }
    g_plant_held = 0;
#endif
    console_mirror(c);
}
