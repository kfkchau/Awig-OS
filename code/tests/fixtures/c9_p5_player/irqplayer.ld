/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-MAINT-15: the position-independent player's link script (player.ld's, plus the global offset table symbol a position-independent link needs): a Linux-style
 * image: 0x400 bytes of setup region then the protected-mode code at 0x100000. player.ld itself is untouched. */
SECTIONS {
  . = 0xFFC00;
  .setup : { *(.setup) }
  . = 0x100000;
  .text : { *(.text.start) *(.text .text.*) }
  .rodata : { *(.rodata .rodata.*) }
  .data : { *(.data .data.*) }
  .got.plt : { _GLOBAL_OFFSET_TABLE_ = .; *(.got.plt) *(.got) }
  .bss : { *(.bss .bss.*) *(COMMON) }
  /DISCARD/ : { *(.note*) *(.comment) *(.eh_frame*) }
}
