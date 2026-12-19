/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the box's entry and exit stubs (C9 P3c; archi :6032 form (b)).
 *
 * The body hosts one minimal guest in the machine's own hardware virtualisation (VMX, extended page
 * tables). This file holds the only two pieces that cannot be C: entering the guest (VMLAUNCH or
 * VMRESUME) with the guest's general registers loaded, and the landing point the machine jumps to on
 * every VM exit, which stores the guest's general registers and returns to the C caller as if
 * vmx_enter had returned. Everything else (VMXON, the VMCS, the page tables, the exit loop, the trail)
 * is vmx.c.
 *
 * THE FRAME OF THE SAVE AREA: struct vmx_gprs in vmx.c is fifteen 64-bit slots in this order — rax, rcx,
 * rdx, rbx, rbp, rsi, rdi, r8 ... r15 — and the guest's rsp and rip live in the VMCS, not here.
 */
    .text

/* int vmx_enter(struct vmx_gprs *g [rdi], int launched [esi])
 *   returns 0 when the guest ran and a VM exit brought us back (the exit stub below returns),
 *   returns 1 when VMLAUNCH/VMRESUME itself failed (CF or ZF set; vmx.c reads the instruction error). */
    .globl vmx_enter
    .type  vmx_enter, @function
vmx_enter:
    push %rbp
    push %rbx
    push %r12
    push %r13
    push %r14
    push %r15
    push %rdi                       /* [rsp] = g: the exit stub finds the save area here            */
    mov  $0x6C14, %rax              /* VMCS field HOST_RSP                                          */
    vmwrite %rsp, %rax              /* the stack the machine hands back on exit points at g         */
    test %esi, %esi                 /* ZF <- (launched == 0); the loads below (mov) leave flags alone */
    mov  %rdi, %rax
    mov  8(%rax),   %rcx
    mov  16(%rax),  %rdx
    mov  24(%rax),  %rbx
    mov  32(%rax),  %rbp
    mov  40(%rax),  %rsi
    mov  48(%rax),  %rdi
    mov  56(%rax),  %r8
    mov  64(%rax),  %r9
    mov  72(%rax),  %r10
    mov  80(%rax),  %r11
    mov  88(%rax),  %r12
    mov  96(%rax),  %r13
    mov  104(%rax), %r14
    mov  112(%rax), %r15
    mov  0(%rax),   %rax
    jnz  1f
    vmlaunch
    jmp  2f
1:  vmresume
2:                                  /* reached only when the entry instruction itself failed        */
    add  $8, %rsp
    pop  %r15
    pop  %r14
    pop  %r13
    pop  %r12
    pop  %rbx
    pop  %rbp
    mov  $1, %eax
    ret
    .size vmx_enter, .-vmx_enter

/* The VM-exit landing point (VMCS HOST_RIP). The machine arrives here with rsp = the HOST_RSP written
 * above, so [rsp] = g, and every general register still holds the guest's value. */
    .globl vmx_exit_stub
    .type  vmx_exit_stub, @function
vmx_exit_stub:
    push %rax                       /* the guest's rax                                              */
    mov  8(%rsp), %rax              /* rax = g                                                      */
    mov  %rcx, 8(%rax)
    mov  %rdx, 16(%rax)
    mov  %rbx, 24(%rax)
    mov  %rbp, 32(%rax)
    mov  %rsi, 40(%rax)
    mov  %rdi, 48(%rax)
    mov  %r8,  56(%rax)
    mov  %r9,  64(%rax)
    mov  %r10, 72(%rax)
    mov  %r11, 80(%rax)
    mov  %r12, 88(%rax)
    mov  %r13, 96(%rax)
    mov  %r14, 104(%rax)
    mov  %r15, 112(%rax)
    pop  %rcx                       /* the guest's rax                                              */
    mov  %rcx, 0(%rax)
    add  $8, %rsp                   /* drop g                                                       */
    pop  %r15
    pop  %r14
    pop  %r13
    pop  %r12
    pop  %rbx
    pop  %rbp
    xor  %eax, %eax
    ret
    .size vmx_exit_stub, .-vmx_exit_stub

.section .note.GNU-stack, "", @progbits
