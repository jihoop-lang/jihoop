#ifndef BRIDGE_H
#define BRIDGE_H

#include <stdint.h>

#define CAPACITY (1u << 2)
#define LABEL "call" "back"
typedef union { int32_t n; float x; } Value;
typedef enum { ADD = 1, MULTIPLY } Kind;
typedef struct Step {
    Kind kind;
    Value value;
    const struct Step *next;
} Step;
typedef int (*Callback)(const Step *);

int twice(int n);
int visit(const Step *s, Callback callback);
static inline int scale(int n) { return twice(n); }

#endif
