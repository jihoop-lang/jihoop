#include <stdio.h>

static unsigned char gap[8197];
static int marker = 37;
static int read_marker(void) { return marker; }
static int (*reader)(void) = read_marker;
static unsigned char tail[131111];

int main(void) {
    if (gap[0] != 0 || gap[8196] != 0 || reader() != 37) return 1;
    if (tail[0] != 0 || tail[65536] != 0 || tail[131110] != 0) return 2;
    gap[8196] = 2;
    tail[65536] = 1;
    tail[131110] = 2;
    puts("zero storage");
    return reader() + gap[8196] + tail[65536] + tail[131110];
}
