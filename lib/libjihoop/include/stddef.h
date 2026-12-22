#ifndef _JIHOOP_STDDEF_H
#define _JIHOOP_STDDEF_H

typedef unsigned long size_t;
typedef long ptrdiff_t;
#define NULL ((void *)0)
#define offsetof(type, field) __builtin_offsetof(type, field)

#endif
