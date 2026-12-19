/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP5's player link script (the P3j tiny guest's): a Linux-style image: 0x400 bytes of setup region then the protected-mode code at 0x100000. */
SECTIONS {
  . = 0xFFC00;
  .setup : { *(.setup) }
  . = 0x100000;
  .text : { *(.text.start) *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .bss : { *(.bss .bss.*) *(COMMON) }
  /DISCARD/ : { *(.note*) *(.comment) *(.eh_frame*) }
}
