/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test fixture · hardware-virtualisation
 * vocabulary as in the Qubes/Xen/seL4 literature. NON-GOAL: no offensive capability; this is the few dozen
 * instructions the body's box runs as its guest (C9 P3c): read three CMOS registers through the clock ports,
 * report each on the report port, and (PROBE) try one undeclared port and one undeclared address. It accepts
 * no shaped answer and decides nothing: every verdict is the body's. Full declaration: SCOPE-STATEMENT.md. */
/* Layout: 8 magic bytes (GUEST_MODULE_MAGIC), then 32-bit protected-mode flat code. The body copies the whole
 * module into the guest's code frame at guest-physical 0x1000 and enters at 0x1008. */
        .code32
        .text
        .globl _start
        .ascii "GOVGUES1"
_start:
        movb $0x09, %al              /* CMOS year  */
        outb %al, $0x70
        inb  $0x71, %al
        movw $0x500, %dx             /* the report port */
        outb %al, %dx
        movb $0x08, %al              /* CMOS month */
        outb %al, $0x70
        inb  $0x71, %al
        outb %al, %dx
        movb $0x07, %al              /* CMOS day   */
        outb %al, $0x70
        inb  $0x71, %al
        outb %al, %dx
#ifdef PROBE
        inb  $0x60, %al              /* an undeclared port: the body must refuse it (all ones) */
        outb %al, %dx
        movb 0x200000, %al           /* an address outside the guest's frames: an EPT violation */
        outb %al, %dx                /* (reached only if the body let the guest see something there) */
#endif
        hlt
        jmp  .
