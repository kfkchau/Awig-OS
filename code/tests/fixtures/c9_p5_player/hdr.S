/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP5's PLAYER: the minimal Linux boot header the box's loader reads (lnx_check, lnx_load): setup_sects=1 (so the protected-mode part
 * starts at file offset 0x400), the 0xAA55 signature, "HdrS", code32_start and pref_address 0x100000, a small init_size. It is the header of
 * tests/fixtures/c9_p3j_guest/hdr.S (C9 P3j's tiny measuring guest, itself C9 P3g0b's), kept as it loaded under the box's loader. */
        .section .setup, "a"
        .org 0x1F1
        .byte 1                         /* setup_sects */
        .org 0x1FE
        .byte 0x55, 0xAA
        .org 0x200
        .byte 0xEB, 0x66                /* the jump; its second byte is the header length the loader copies */
        .ascii "HdrS"
        .word 0x020f                    /* version */
        .org 0x211
        .byte 0x01                      /* loadflags: loaded high */
        .org 0x214
        .long 0x100000                  /* code32_start */
        .org 0x258
        .quad 0x100000                  /* pref_address */
        .org 0x260
        .long 0x20000                   /* init_size */
        .org 0x400
