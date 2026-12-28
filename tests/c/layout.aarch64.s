// Check each input alignment before passing 40 to the Jihoop object.
.data
.balign 128
value: .quad 20
.section .rodata
.balign 512
extra: .quad 20
.comm state,8,1024
.text
.balign 256
.global main
.type main, %function
main:
    adr x0, main
    tst x0, #255
    b.ne fail
    adr x0, value
    tst x0, #127
    b.ne fail
    adr x1, extra
    tst x1, #511
    b.ne fail
    adr x2, state
    tst x2, #1023
    b.ne fail
    ldr x0, [x0]
    ldr x1, [x1]
    add x0, x0, x1
    str x0, [x2]
    ldr x0, [x2]
    b answer
fail:
    mov x0, #1
    ret
.section .note.GNU-stack,"",%progbits
