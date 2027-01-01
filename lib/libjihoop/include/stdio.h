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

#include <stdarg.h>
typedef struct __jihoop_file FILE;
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#ifdef __JIHOOP_OBJECT__
extern FILE *stdin;
extern FILE *stdout;
extern FILE *stderr;
#else
#define stdin ((FILE *)1)
#define stdout ((FILE *)2)
#define stderr ((FILE *)3)
#endif
int fprintf(FILE *stream, const char *format, ...);
int fputc(int ch, FILE *stream);
int fflush(FILE *stream);
int ferror(FILE *stream);
int feof(FILE *stream);
void clearerr(FILE *stream);
void perror(const char *message);
#ifndef __JIHOOP_OBJECT__
int __jihoop_vfprintf(FILE *stream, const char *format, const va_list *args);
int __jihoop_vsnprintf(char *dest, size_t n, const char *format, const va_list *args);
#define vfprintf(f, fmt, ap) __jihoop_vfprintf(f, fmt, &(ap))
#define vprintf(fmt, ap) vfprintf(stdout, fmt, ap)
#define vsnprintf(s, n, fmt, ap) __jihoop_vsnprintf(s, n, fmt, &(ap))
#endif
#ifndef __wasi__
FILE *fopen(const char *path, const char *mode);
FILE *freopen(const char *path, const char *mode, FILE *stream);
int fclose(FILE *stream);
int fseek(FILE *stream, long offset, int origin);
long ftell(FILE *stream);
void rewind(FILE *stream);
size_t fread(void *dest, size_t size, size_t count, FILE *stream);
size_t fwrite(const void *src, size_t size, size_t count, FILE *stream);
#if defined(__linux__) || defined(__APPLE__)
FILE *open_memstream(char **bufp, size_t *sizep);
#endif
#endif

#endif
