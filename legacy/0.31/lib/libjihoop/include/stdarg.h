#ifndef _JIHOOP_STDARG_H
#define _JIHOOP_STDARG_H

/* Source calls use one Core word per promoted scalar. */
#ifndef __JIHOOP_OBJECT__
typedef struct __jihoop_va_list {
    long long *words;
    long long count;
} va_list;
#define va_start(ap, last) ((void)((ap) = (va_list){__builtin_va_start(last), __builtin_va_count()}))
#define va_copy(dst, src) ((void)((dst) = (src)))
#define va_end(ap) ((void)((ap).count = 0))
long long *__jihoop_va_next(va_list *ap);
#define va_arg(ap, type) (*(type *)__jihoop_va_next(&(ap)))
#endif

#endif
