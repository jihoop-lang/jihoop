# Exercise text, writable data, constants and common storage at runtime.
.data
.balign 128
value: .quad 20
.section .rodata
.balign 512
extra: .quad 22
.comm state,8,1024
.text
.balign 256
.global main
.type main, @function
main:
    lea main(%rip), %rax
    test $255, %rax
    jnz fail
    lea value(%rip), %rax
    test $127, %rax
    jnz fail
    lea extra(%rip), %rcx
    test $511, %rcx
    jnz fail
    lea state(%rip), %rdx
    test $1023, %rdx
    jnz fail
    mov (%rax), %rax
    add (%rcx), %rax
    mov %rax, (%rdx)
    mov (%rdx), %rax
    ret
fail:
    mov $1, %eax
    ret
.section .note.GNU-stack,"",@progbits
