#include <stdint.h>
#include <stdio.h>

int main(void) {
    int b0, b1, b2, a1, a2, count;
    if (scanf("%d%d%d%d%d%d", &b0, &b1, &b2, &a1, &a2, &count) != 6) return 1;
    int x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (int i = 0; i < count; ++i) {
        char op;
        if (scanf(" %c", &op) != 1) return 1;
        if (op == 'R') {
            if (scanf("%d%d%d%d", &x1, &x2, &y1, &y2) != 4) return 1;
            continue;
        }
        int x;
        if (scanf("%d", &x) != 1) return 1;
        const int64_t sum = (int64_t)b0 * x + (int64_t)b1 * x1 + (int64_t)b2 * x2
                          - (int64_t)a1 * y1 - (int64_t)a2 * y2;
        int64_t y = sum >= 0 ? (sum + 8192) / 16384 : -((-sum + 8192) / 16384);
        if (y > 32767) y = 32767;
        if (y < -32768) y = -32768;
        x2 = x1;
        x1 = x;
        y2 = y1;
        y1 = (int)y;
        printf("%d\n", y1);
    }
    printf("state %d %d %d %d\n", x1, x2, y1, y2);
    return 0;
}
