#ifndef _JIHOOP_STRING_H
#define _JIHOOP_STRING_H

#include <stddef.h>
size_t strlen(const char *s);
int strcmp(const char *a, const char *b);
int memcmp(const void *a, const void *b, size_t n);
void *memcpy(void *dest, const void *src, size_t n);
void *memset(void *dest, int value, size_t n);

#endif
