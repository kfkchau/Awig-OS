/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9 P3j's tiny measuring guest link script. The file is a Linux-style image: 0x400 bytes of setup region (boot sector, setup header)
 * then the protected-mode code at 0x100000 (file offset 0x400). C9-MAINT-15: plus the global offset table symbol the position-independent link needs
 * (build.sh links an ELF first and flattens it by objcopy); the absolute build (build-absolute.sh) has no table and is unchanged by the line. */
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
