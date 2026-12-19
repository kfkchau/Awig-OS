/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP6a's memory player link script: the player's own (a Linux-style image: 0x400 bytes of setup region then the protected-mode code at
 * 0x100000) plus the global offset table symbol a position-independent link needs when the output is a raw binary. */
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
