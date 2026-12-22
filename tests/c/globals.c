#include "globals.h"
Counter counter = { .value = 19 };
int items[3] = { 2, 20, 3 };
const int limit = 42;
int *current = &items[1];
int increment(void) { return ++counter.value + *current; }
