#ifndef _JIHOOP_STDLIB_H
#define _JIHOOP_STDLIB_H

#include <stddef.h>
#define EXIT_SUCCESS 0
#define EXIT_FAILURE 1
void exit(int status);
void abort(void);
int abs(int value);
long labs(long value);
long long llabs(long long value);
int atoi(const char *text);
long atol(const char *text);
long long atoll(const char *text);
long strtol(const char *text, char **end, int base);
unsigned long strtoul(const char *text, char **end, int base);
long long strtoll(const char *text, char **end, int base);
unsigned long long strtoull(const char *text, char **end, int base);
void *malloc(size_t n);
void *aligned_alloc(size_t alignment, size_t n);
void *calloc(size_t count, size_t size);
void *realloc(void *p, size_t n);
void free(void *p);

#if defined(__linux__) || defined(__APPLE__) || defined(__jihoox__)
char *realpath(const char *path, char *resolved);
#endif
#endif
