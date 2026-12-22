// Build this side with jihoop cc. The peer may use a system C compiler.
extern int start;
extern int step(int);
extern double twice(float);

int table[] = {1, 20, 3};
int *cursor = table + 1;
static int *source = &start;
static const char *label = "object";
static int add(int n) { return n + *cursor; }
static int (*combine)(int) = add;
int (*apply)(int) = step;

int answer(void) {
    if (label[0] != 'o' || label[5] != 't') return 1;
    if (twice(21.25f) != 42.5 || apply != step) return 2;
    *cursor += 1;
    return combine(step(*source));
}
