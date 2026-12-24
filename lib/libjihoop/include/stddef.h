#ifndef _JIHOOP_STDDEF_H
#define _JIHOOP_STDDEF_H

#ifdef _WIN64
typedef unsigned long long size_t;
typedef long long ptrdiff_t;
#else
typedef unsigned long size_t;
typedef long ptrdiff_t;
#endif
#define NULL ((void *)0)
#define offsetof(type, field) __builtin_offsetof(type, field)

#endif
