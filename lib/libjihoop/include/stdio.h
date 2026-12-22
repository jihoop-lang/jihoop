#ifndef _JIHOOP_STDIO_H
#define _JIHOOP_STDIO_H

#include <stddef.h>
#define EOF (-1)
int putchar(int ch);
int getchar(void);
int puts(const char *s);
int printf(const char *format, ...);
int sprintf(char *dest, const char *format, ...);
int snprintf(char *dest, size_t n, const char *format, ...);

#endif
