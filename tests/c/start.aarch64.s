// Enter a freestanding C main(void) and pass its result to Linux exit.
.text
.globl _start
_start:
    bl main
    mov x8, #93
    svc #0
.section .note.GNU-stack,"",%progbits
