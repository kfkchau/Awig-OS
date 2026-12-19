/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — shared declarations (C7 P3b-1; design/54 §7 P3b-1).
 *
 * The freestanding memory body's one header: the multiboot info shape the loader hands us,
 * and the four surfaces the body brings up on the metal — a polled serial line, a physical
 * frame allocator (PMM), virtual memory / paging (VMM), and a kernel heap. Hand-written and
 * read whole (design/47 §2 I3, §9): no opaque code in the signed base. The only DERIVED file
 * is rows_digest.h (the twelve rows' digest), included at the bottom.
 */
#ifndef BODY_H
#define BODY_H

#include <stdint.h>
#include <stddef.h>

/* ── Multiboot1 ──────────────────────────────────────────────────────────────────────────
 * The loader leaves this magic in eax at _start and a pointer to the info structure in ebx. */
#define MULTIBOOT_BOOTLOADER_MAGIC 0x2BADB002u
#define MB_FLAG_MODS               (1u << 3)   /* info.flags bit 3: mods_count/mods_addr valid (C7 P3b-4c) */
#define MB_FLAG_MMAP               (1u << 6)   /* info.flags bit 6: mmap_length/mmap_addr valid */

struct mb_info {
    uint32_t flags;
    uint32_t mem_lower, mem_upper;
    uint32_t boot_device;
    uint32_t cmdline;
    uint32_t mods_count, mods_addr;
    uint32_t syms[4];
    uint32_t mmap_length;   /* offset 44 */
    uint32_t mmap_addr;     /* offset 48 */
    /* C9 P2b — the fields between the mmap and the framebuffer are carried only to place the
     * framebuffer description at its multiboot1 offset (88); the body reads none of them. */
    uint32_t drives_length, drives_addr, config_table, boot_loader_name, apm_table;
    uint32_t vbe_control_info, vbe_mode_info;
    uint16_t vbe_mode, vbe_interface_seg, vbe_interface_off, vbe_interface_len;
    /* C9 P2b — THE SCREEN the loader hands back (valid iff flags bit 12, MB_FLAG_FRAMEBUFFER). */
    uint64_t framebuffer_addr;   /* offset 88: physical address of the text buffer or the pixels */
    uint32_t framebuffer_pitch;  /* bytes per row (pixels) or per text row                      */
    uint32_t framebuffer_width;  /* pixels, or text columns                                     */
    uint32_t framebuffer_height; /* pixels, or text rows                                        */
    uint8_t  framebuffer_bpp;
    uint8_t  framebuffer_type;   /* MB_FB_TYPE_*                                                */
    uint8_t  fb_red_pos, fb_red_size, fb_green_pos, fb_green_size, fb_blue_pos, fb_blue_size;
};
_Static_assert(offsetof(struct mb_info, framebuffer_addr) == 88, "multiboot1 framebuffer_addr sits at 88");
_Static_assert(offsetof(struct mb_info, framebuffer_type) == 109, "multiboot1 framebuffer_type sits at 109");
#define MB_FLAG_FRAMEBUFFER        (1u << 12)  /* info.flags bit 12: the framebuffer fields are valid (C9 P2b) */
#define MB_FB_TYPE_RGB             1u          /* a linear framebuffer of direct RGB pixels                */
#define MB_FB_TYPE_EGA_TEXT        2u          /* the EGA text buffer: 16-bit (attribute << 8 | char) cells  */

/* One multiboot1 module descriptor (mbi->mods_addr points at an array of these; C7 P3b-4c). The
 * module's bytes are the physical range [mod_start, mod_end) — the body reads them through its direct
 * map after vmm_init, and the PMM reserves the range so the program never gets a module frame. */
struct mb_mod {
    uint32_t mod_start;
    uint32_t mod_end;
    uint32_t cmdline;
    uint32_t pad;
} __attribute__((packed));

/* C7 P3b-4c — the ONE sealed image, carried as the first multiboot module. kmain sets these from
 * mbi->mods after vmm_init; 0/0 when no module is attached (every non-interp body build). */
extern uint64_t g_sealed_module_phys;
extern uint64_t g_sealed_module_len;
extern int g_guest_standing;   /* sh1_p5i: 1 only when the guest module is declared standing and its bytes hash to the declared digest (defined in kmain.c) */

/* One BIOS/e820 memory-map entry, as the loader presents it. `size` does not count itself, so
 * the next entry sits at (uint8_t*)entry + entry->size + 4. type 1 == available RAM. */
struct mb_mmap_entry {
    uint32_t size;
    uint64_t addr;
    uint64_t len;
    uint32_t type;
} __attribute__((packed));

/* ── Serial: a polled 16550 UART on COM1 (0x3F8), output only ─────────────────────────────*/
void serial_init(void);
void serial_putc(char c);
void serial_puts(const char *s);
void serial_puthex32(uint32_t v);
void serial_puthex64(uint64_t v);

/* ── The screen console (C9 P2b): every byte serial_putc sends to COM1 is mirrored to the screen the
 * loader described, AFTER the COM1 write; the COM1 stream itself is unchanged. No screen described -> the
 * console stays off and draws nothing. console.c. */
void console_init(uint32_t magic, const struct mb_info *mbi);  /* read the info block's screen, once     */
void console_paging_ready(void);   /* called by vmm_init once the body's own tables are live: map + repaint */
void console_putc(char c);         /* the mirror: one byte onto the screen (CR, LF honoured; scrolls)      */

/* ── The higher-half layout (C7 P3b-4m, L20 — the hosted program owns the standard low range) ─────
 * An ordinary program is linked to load at the platform's CANONICAL BASE (0x400000 on x86_64), and the
 * interpreter is such a program (ET_EXEC first LOAD at 0x400000) that cannot be moved. So the body never
 * claims that range: its own image sits at 1 MiB, BENEATH the canonical base; it reaches all physical
 * memory through its OWN DIRECT MAP in the higher half (DIRECT_MAP_BASE + phys); the supervisor identity
 * map is kept only for [0, CANONICAL_BASE) (the body's image and low memory) and WITHDRAWN from the
 * program's range (CANONICAL_BASE up), so a user page is mappable from the canonical base. */
#define CANONICAL_BASE   0x400000ull            /* the x86_64 ET_EXEC base: the program's range starts here,
                                                 * the dividing address the withdrawal keeps beneath (the ONE
                                                 * place this magic number is named — body.h) */
#define DIRECT_MAP_BASE  0xffff800000000000ull  /* the conventional higher-half direct-map base (PML4[256]) */
#define DIRECT_MAP_MAX   (1024ull * 1024ull * 1024ull)  /* the CAP the direct map covers: [0, 1 GiB). kmain
                                                 * checks the loader-reported physical max against it — a guest
                                                 * with more RAM than the cap faults the check (precision 1) */

/* THE ONE ACCESSOR: the body reaches a physical address through its own direct map, never at its identity
 * address (withdrawn from the program's range). Every frame the body touches after vmm_init — page tables,
 * PMM frames, the enclosure's segment copies — goes through this. Valid only once vmm_init has installed
 * the direct map (before then the boot scaffold's low identity map is active; pmm_init reads the low mmap
 * on that scaffold). */
static inline void *phys_to_virt(uint64_t phys) {
    return (void *)(DIRECT_MAP_BASE + phys);
}

/* ── PMM: a bitmap physical frame allocator over 4 KiB frames ─────────────────────────────*/
#define FRAME_SIZE 4096u

void     pmm_init(const struct mb_info *mbi);   /* parse the mmap; reserve the body's frames */
uint32_t pmm_alloc(void);                        /* a free physical frame address, or 0 (OOM) */
void     pmm_free(uint32_t frame);
uint32_t pmm_free_count(void);
uint64_t pmm_take_run(uint32_t nframes, uint32_t align_frames);   /* C9 P3e-A: a contiguous, aligned run of
                                                  * free frames (the box's guest RAM), or 0 */
uint64_t pmm_reported_max(void);                 /* the highest physical addr the loader's mmap reports
                                                  * (UNCLAMPED — the direct-map cap check reads this) */

/* ── VMM: four-level paging (x86_64 long mode), 4 KiB pages ──────────────────────────────────────────────────────*/
void vmm_init(void);                    /* build+install the body's own four-level tables + the direct map */
int  vmm_map(uint64_t virt, uint64_t phys);   /* map one page (supervisor); 0 ok, -1 if no table frame */
int  vmm_map_user(uint64_t virt, uint64_t phys); /* map one USER page (ring 3) — the enclosure loader (P3b-4a) */
void vmm_unmap(uint64_t virt);
void vmm_unmap_in(uint64_t cr3, uint64_t virt);  /* C7 P3b-6c(iii) A4: unmap in a given hierarchy (active map) */
int  vmm_map_high_range(uint64_t phys, uint64_t len); /* C9 P2b: reach [phys, phys+len) above the direct map's
                                                     * cap at DIRECT_MAP_BASE + phys (the framebuffer); 0 ok */
/* C9 P3i — A DEVICE WINDOW, UNCACHED, WHEREVER THE FIRMWARE PUT IT (ioremap form). The body keeps ONE fixed PML4
 * entry, DEVICE_MAP_PML4_INDEX, over a table of its own (installed in vmm_init, copied by vmm_map_new beside the
 * direct map's entry, so every enclosure map sees the region). vmm_map_device maps [phys, phys+len) there with
 * 4 KiB leaves whose attribute bits select an UNCACHEABLE entry of IA32_PAT AS READ AT THE CALL, and returns the
 * VIRTUAL ADDRESS (not phys_to_virt: the device lies anywhere up to the machine's physical-address width, past
 * the 512 GiB the direct map's PML4 entry spans). 0 on refusal, with a printed reason. The screen's own path
 * (vmm_map_high_range, write-back) is untouched. */
#define DEVICE_MAP_PML4_INDEX 257                                              /* the next entry above the direct map's 256 */
#define DEV_BASE   (0xffff000000000000ull | ((uint64_t)DEVICE_MAP_PML4_INDEX << 39))   /* 0xffff808000000000 */
#define DEV_UC     1                                                           /* the one attribute this unit builds */
uint64_t vmm_map_device(uint64_t phys, uint64_t len, int attr);
/* the self-check is a BUILD FLAG (-DP3I_DEVMAP_CHECK, or either plant, which implies it): absent from the product
 * build, so no boot line is added. kmain.c calls it right after "VMM: paging enabled". */
#if defined(PLANT_P3I_NO_PWT_PCD) || defined(PLANT_P3I_PML4_NOT_COPIED)
#ifndef P3I_DEVMAP_CHECK
#define P3I_DEVMAP_CHECK
#endif
#endif
#ifdef P3I_DEVMAP_CHECK
void p3i_devmap_check(void);
#endif
uint64_t vmm_query(uint64_t virt);       /* the PTE mapping virt (0 if unmapped) — the layout self-check reads it */
int  vmm_program_range_identity_withdrawn(void); /* 1 iff no supervisor identity huge page covers [CANONICAL_BASE, 1 GiB) */

/* ── The box (C9 P3c; vmx.c): one minimal guest run in the machine's own hardware virtualisation ───────────
 * A multiboot module whose own leading 8 bytes are GUEST_MODULE_MAGIC is the guest image (recognised BY
 * CONTENT, like the tree and segment modules; 0/0 when none). box_run is called once, after clock_selfcheck:
 * with a guest module and a usable VMX it runs the guest and prints the trail; otherwise it prints
 * `BOX: none (<reason>)` and nothing else changes. Every box structure is a pmm_alloc frame (no static page). */
#define GUEST_MODULE_MAGIC_BYTES 'G', 'O', 'V', 'G', 'U', 'E', 'S', '1'
extern uint64_t g_guest_module_phys;
extern uint64_t g_guest_module_len;
void box_run(void);

/* sh1_p5t BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BOX AND THE ONE PROGRAM IN TURNS ON THE ONE CPU (AWIG-SH1 P5T; the keys' road, part A). A guest declared standing (g_guest_standing, part B) is brought up inside the interpreter floor, after the program's
 * environment stands, and runs as ONE RUN WITH PAUSES: box_run is kept whole and runs on the run's own stack as a coroutine. The handle between the turns is ONE static of serve.c (never of vmx.o). The program's read
 * of fd 0 with no key gives the box its turns until the box ends, and the box's end gives the program the end of input. Every other guest runs as today. */
struct sh1_p5t_handle {
    uint64_t box_ctx[8];            /* the box's side while the program runs: rip, rbx, rbp, r12-r15, rsp (the body's own setjmp shape) */
    uint64_t prog_ctx[8];           /* the program's side while the box runs */
    uint64_t stack_pa;              /* the run's own stack: one contiguous run of frames taken at the bring-up, before box_run is entered */
    uint64_t cr3;                   /* the CR3 the bring-up read; the VMCS host CR3 is this one */
    uint32_t stack_frames;
    volatile uint32_t alive;        /* 1 from the box's first pause until box_run has returned */
    volatile uint32_t stop;         /* the stop flag, read at the loop top: the program ended, the box is ended in order */
    volatile uint32_t end_req;      /* the turn-end request: set (part C's key branch) so the loop ends the turn at once */
    uint32_t turns;                 /* the turns the box has been given */
    uint32_t started;               /* the coroutine was started */
    uint32_t finished;              /* the stack is given back and BOX-TURNS is printed (once) */
};
extern uint64_t g_sh1_p5t_hz;       /* the guest clock's TSC rate, measured at today's place for a standing guest (defined in kmain.c) */
extern uint64_t g_sh1_p5t_span;     /* the TSC span of that measure (BOX-TSC prints it) */
uint64_t box_rate_p5t(uint64_t *span);                      /* vmx.c: the one call of box_measure_tsc_hz for kmain.c */
uint64_t box_p5t_tss_base(uint64_t gdt_base, uint32_t sel);  /* vmx.c: the base of the TSS descriptor the enclosure's GDT holds at sel (the host TR of a standing guest) */
struct sh1_p5t_handle *sh1_p5t_handle(void);                /* serve.c: the one handle */
void box_p5t_start(struct sh1_p5t_handle *h, uint64_t top); /* vmx.c: the program's side: start box_run on the run's own stack; returns at its first pause or its end */
void box_p5t_resume(struct sh1_p5t_handle *h);              /* vmx.c: the program's side: give the box one turn; returns at the box's pause or its end */
void box_p5t_pause(void);                                   /* vmx.c: the box's side: pause and hand the CPU back to the program */
int  box_p5t_turn_over(uint32_t reason);                    /* vmx.c: 1 when the exit just served ends the box's turn (its heartbeat, the turn-end request, the stop) */
int  box_p5t_stop_asked(void);                              /* vmx.c: the stop flag */
void sh1_p5t_bringup(void);                                 /* serve.c: take the stack and start the box, inside the interpreter floor */
void sh1_p5t_leave(void);                                   /* serve.c: end a box that still stands, in order, at the program's end */
int  sh1_p5t_read0(uint64_t a0);                            /* serve.c: 1 when a standing box stood and has run its turns to its end (the read then gives the end of input) */
/* sh1_p5t END */

/* sh1_s3b BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE SHELL AS THE BODY's ONE PROGRAM ON THE STICK, ITS SCREEN HELD (AWIG-SH1 S3B). Under the build define SHELL_ON_STICK the serial line's one choke point (serial.c, serial_putc) holds every byte but the program's own
 * between the body's last line before the program and the program's end, and ONE line after the end counts them. The three calls below are the hold's whole surface: its begin (enclosure.c, after the handover line), the program's
 * pass (serve.c, around the program's own write loops of fd 1 and fd 2) and its end (serve.c at exit_group; enclosure.c once more after the run returns; idt.c before a ring-0 fault's lines). With the define unset each
 * call is an empty statement, so every kept build is byte-equal to the base. */
#if defined(SHELL_ON_STICK)
void sh1_s3b_hold_begin(void);   /* serial.c: the hold on, the pass off, the counts at zero */
void sh1_s3b_pass(int on);       /* serial.c: 1 while the program's own bytes are written, 0 after */
void sh1_s3b_hold_end(void);     /* serial.c: when the hold was on, turn it off and print the one count line; otherwise nothing */
#else
#define sh1_s3b_hold_begin() ((void)0)
#define sh1_s3b_pass(on)     ((void)0)
#define sh1_s3b_hold_end()   ((void)0)
#endif
/* sh1_s3b END */

/* sh1_k9 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * WHERE NO KEY CAN REACH THE SHELL, THE SCREEN SAYS SO AND WHY (AWIG-SH1 K9): one kept case and reason, handed to serve.c by vmx.c's print sites. SH1_K9_ON stands on the stick's build (SHELL_ON_STICK) and not under PLANT_SH1_K9_OFF; in every
 * other build the call is an empty statement and no line of the part is compiled, so every other object is byte-equal to SH1-K8's. The case: 1 the box did not start, 2 no USB controller answers, 3 the worker ended. */
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K9_OFF)
#define SH1_K9_ON 1
void sh1_k9_keep(uint32_t cs, const char *why);   /* serve.c: keep the case and the reason (the first keep stands; case 1 replaces a kept case 2); a reason over 80 bytes ends in three dots */
#else
#define sh1_k9_keep(cs, why) ((void)0)
#endif
/* sh1_k9 END */

/* sh1_k12 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BODY READS THE COMPUTER'S OWN KEYBOARD FOR THE SHELL (AWIG-SH1 K12): SH1_K12_ON stands on the stick's build (SHELL_ON_STICK) and not under PLANT_SH1_K12_OFF; in every other build the three calls are empty forms (no text at all for the dispatch line) and no line of the part
 * is compiled, so every other object is byte-equal to the commit the part started from. The read (serve.c) is taken first in the read dispatch; the bring-up reads the controller's status port once; the end line prints at the program's end. */
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K12_OFF)
#define SH1_K12_ON 1
#define SH1_K12_DISPATCH(a0, a1, a2, ans) if (sh1_k12_read0(a0, a1, a2, ans)) { break; }   /* the read dispatch's one line (serve.c): where it is not built the line is no text at all, so the code stays byte-equal */
int  sh1_k12_read0(uint64_t a0, uint64_t a1, uint64_t a2, uint64_t *ans);   /* serve.c: 1 when this road stands and answered the read of fd 0 (ans is set) */
void sh1_k12_bringup(void);                                                 /* serve.c: the status port read once, the one command, the one start line */
void sh1_k12_print(void);                                                   /* serve.c: the end line, where the road stands */
#else
#define SH1_K12_DISPATCH(a0, a1, a2, ans)
#define sh1_k12_bringup() ((void)0)
#define sh1_k12_print() ((void)0)
#endif
/* sh1_k12 END */

/* sh1_k14 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE SHELL'S READ GETS THE PROCESSOR BACK BY THE BODY'S CLOCK, WHATEVER THE WORKER DOES (AWIG-SH1 K14): a box turn is DUE when the body's clock has run one hundredth of a second (the rate g_sh1_p5t_hz divided by 100, never typed) past the clock noted at the
 * turn's begin. SH1_K14_ON stands on the builds that carry LEDGER_ON_BODY (the stick's and the keys' windows') and not under PLANT_SH1_K14_OFF; in every other build, and under the off word, each line below is empty text, no line of the part is compiled and
 * every object equals the commit the part started from. The turn's end test asks serve.c at the end of each exit (SH1_K14_OVER) and the halt wait asks it at each pass (SH1_K14_WAIT) and leaves by its own wake path where the turn is due; serve.c keeps the
 * counts and the cause, vmx.c keeps no state. PLANT_SH1_K14_NO_PREEMPT_END (lab only, its own word, not taken out by the off word) takes away the timer's end of a turn: it is the lab's form of a fast processor, whose idle worker never lets the timer run out. */
#if defined(LEDGER_ON_BODY) && !defined(PLANT_SH1_K14_OFF)
#define SH1_K14_ON 1
void     sh1_k14_note(void);                                   /* serve.c: the body's clock noted at a turn's begin */
uint32_t sh1_k14_end(uint32_t timer, uint32_t asked);          /* serve.c: at an exit's end: 1 where the turn ends (the timer's exit, an end or stop asked, or the turn is due); counts the cause */
uint32_t sh1_k14_wait(void);                                   /* serve.c: in the halt wait: 1 where the turn is due (counted once for the turn) */
void     sh1_k14_print(void);                                  /* serve.c: the one count line at the program's end */
#define SH1_K14_WAIT   if (sh1_k14_wait() != 0) { break; }
#ifdef PLANT_SH1_K14_NO_PREEMPT_END
#define SH1_K14_OVER(reason, h)   return sh1_k14_end(0u, ((h)->end_req != 0 || (h)->stop != 0) ? 1u : 0u) != 0;
#else
#define SH1_K14_OVER(reason, h)   if (sh1_k14_end((reason) == R_PREEMPT ? 1u : 0u, ((h)->end_req != 0 || (h)->stop != 0) ? 1u : 0u) != 0) { return 1; }
#endif
#else
#define sh1_k14_note() ((void)0)
#define sh1_k14_print() ((void)0)
#define SH1_K14_WAIT
#ifdef PLANT_SH1_K14_NO_PREEMPT_END
#define SH1_K14_OVER(reason, h)   return (h)->end_req != 0 || (h)->stop != 0;
#else
#define SH1_K14_OVER(reason, h)
#endif
#endif
/* sh1_k14 END */

#ifdef WORKER_MODULE
/* C9-MAINT-4 (archi :6236 (c)) — THE WORKER MODULE: the GRANT build carries its sealed lwIP worker as a
 * multiboot module (worker.img = these 8 magic bytes, then the unchanged prover.elf bytes) instead of an
 * incbin'd payload, so the body image stays under CANONICAL_BASE. Recognised BY CONTENT in any position
 * after mods[0], like the tree, segment and guest modules; distinct from GOVPROB1, GOVSEGM1 and GOVGUES1. */
#define WORKER_MODULE_MAGIC_BYTES 'G', 'O', 'V', 'W', 'O', 'R', 'K', '1'
#endif

/* ── Heap: allocate/free over the body's own region ───────────────────────────────────────*/
void  heap_init(void);
void *kmalloc(uint32_t size);
void  kfree(void *p);

/* ── The twelve rows' digest — DERIVED from the seam_act_definition rows (A3, §9) ─────────*/
#include "rows_digest.h"

#endif /* BODY_H */
