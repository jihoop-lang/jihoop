#ifndef _JIHOOP_ASSERT_H
#define _JIHOOP_ASSERT_H
void __assert_fail(const char *expr, const char *file, unsigned line, const char *function);
#if __STDC_VERSION__ >= 201112L
#define static_assert _Static_assert
#endif
#endif

#undef assert
#ifdef NDEBUG
#define assert(expr) ((void)0)
#else
#define assert(expr) ((expr) ? (void)0 : __assert_fail(#expr, __FILE__, __LINE__, __func__))
#endif
