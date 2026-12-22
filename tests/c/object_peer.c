extern int answer(void);
extern int table[3];
extern int *cursor;
extern int (*apply)(int);
int start = 20;

int step(int n) { return n + 1; }
double twice(float x) { return 2.0 * x; }

int main(void) {
    if (cursor != &table[1] || apply(21) != 22) return 3;
    int result = answer();
    if (table[1] != 21) return 4;
    return result;
}
