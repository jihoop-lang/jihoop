#include "bridge.h"

static int bias(int n) { return n + 1; }

int visit(const Step *s, Callback callback) {
    if (s->kind != MULTIPLY || !s->next) return -1;
    return twice(s->value.n) + bias(callback(s->next));
}
