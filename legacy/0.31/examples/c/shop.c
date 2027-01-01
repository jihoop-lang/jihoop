#include "quote.h"
#include <stdio.h>

int valid_name(const char *name) { return name[0] == 'T'; }

static double discount(double subtotal) { return subtotal - 0.5; }

int main(void) {
    Item item = {"Tea", 10, 4.25f};
    double total = quote(&item, discount);
    if (total != 42.0) return 1;
    printf("%s: %.2f\n", item.name, total);
    return 0;
}
