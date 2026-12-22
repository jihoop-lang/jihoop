#ifndef _JIHOOP_STDLIB_H
#define _JIHOOP_STDLIB_H

#include <stddef.h>
#define EXIT_SUCCESS 0
#define EXIT_FAILURE 1
void exit(int status);
int abs(int value);
int atoi(const char *text);
void *malloc(size_t n);
void *aligned_alloc(size_t alignment, size_t n);
void *calloc(size_t count, size_t size);
void free(void *p);

#endif
