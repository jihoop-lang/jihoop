/* A jump into the loop body bypasses the false condition. The label has a
   separate namespace from the counter, and the backward jump visits it six times. */
int main(void) {
    int step = 6;
    int n = 0;
    goto step;
    while (0) {
    step:
        n += 7;
        if (--step) goto step;
    }
    return n;
}
