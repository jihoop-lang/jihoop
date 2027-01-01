#include <stdio.h>
#include <string.h>

static unsigned char scratch[8200];
static const char *greeting = "stored";
static int table[] = {3, 5, 8, 13};
int *cursor = &table[1];
int total;
int total = 5 * 2;

static int observe(void) {
    return total;
}

typedef int (*Read)(void);
struct Readers { Read first, second; };
static int fallback(void) { return -1; }
static struct Readers readers = {fallback, observe};

static int add(int n) {
    static int calls = 1;
    static int saved;
    saved += n;
    total += calls++;
    return saved;
}

int main(void) {
    static int total = 1;
    if (scratch[8199] != 0 || strcmp(greeting, "stored") != 0) return 1;
    scratch[8199] = (unsigned char)add(*cursor++);
    if (add(*cursor) != 13 || scratch[8199] != 5 || total != 1 || observe() != 13) return 2;
    printf("%s %d\n", greeting, add(29));
    if (readers.first() != -1 || readers.second() != 16) return 3;
    return 42;
}
