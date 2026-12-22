#include <assert.h>
#include <ctype.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static_assert(CHAR_BIT == 8, "byte strings");
static size_t (*length)(const char *) = strlen;

int main(void) {
    char data[32] = "abcdef";
    int (*absolute)(int) = &abs;
    assert(length == &strlen && length(data) == 6 && absolute(-42) == 42);
    assert(memmove(data + 1, data, 6) == data + 1);
    assert(!strcmp(data, "aabcdef"));
    assert(memmove(data, data + 1, 7) == data);
    assert(!strcmp(data, "abcdef"));
    assert(memchr(data, 0, 6) == NULL && memchr(data, 'c', 3) == data + 2);
    assert(strcpy(data, "abc") == data && strcat(data, "xyz") == data);
    assert(!strncmp(data, "abcde", 3) && strncmp(data, "abcde", 4) > 0);
    assert(strncat(data, "abc", 2) == data && !strcmp(data, "abcxyzab"));
    assert(strchr(data, 'a') == data && strrchr(data, 'a') == data + 6);
    assert(strrchr(data, 0) == data + 8 && strchr(data, 0) == data + 8);
    assert(strstr(data, "xyz") == data + 3 && strstr(data, "") == data && !strstr(data, "missing"));
    assert(strspn(data, "abc") == 3 && strcspn(data, "zx") == 3 && strpbrk(data, "yq") == data + 4);
    strncpy(data, "a", 5);
    assert(!memcmp(data, "a\0\0\0\0z", 6));
    assert(isdigit('9') && isalpha('Z') && islower('a') && isupper('B') && isalnum('3'));
    assert(isspace('\v') && iscntrl('\0') && isblank('\t') && !isblank('\n'));
    assert(isprint(' ') && !isgraph(' ') && ispunct('@') && isxdigit('f') && !isxdigit('g'));
    assert(toupper('a') == 'A' && tolower('B') == 'b' && tolower(EOF) == EOF && !isalpha(255));
    return 42;
}
