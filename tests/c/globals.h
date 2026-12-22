#ifndef GLOBALS_H
#define GLOBALS_H

typedef struct Counter { int value; } Counter;
extern Counter counter;
extern int items[3];
extern const int limit;
extern int *current;
int increment(void);

#endif
