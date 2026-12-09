#include <stdint.h>
#include <stdio.h>

static int stamps[100000];
static int values[100000];

static int64_t round_even(int64_t numerator, int denominator) {
    int negative = numerator < 0;
    int64_t abs_value = negative ? -numerator : numerator;
    int64_t quotient = abs_value / denominator;
    int64_t remainder = (abs_value % denominator) * 2;
    if (remainder > denominator || (remainder == denominator && quotient % 2)) ++quotient;
    return negative ? -quotient : quotient;
}

int main(void) {
    int count, queries, max_gap;
    if (scanf("%d%d%d", &count, &queries, &max_gap) != 3) return 1;
    for (int i = 0; i < count; ++i)
        if (scanf("%d%d", &stamps[i], &values[i]) != 2) return 1;
    for (int i = 0; i < queries; ++i) {
        int t;
        if (scanf("%d", &t) != 1) return 1;
        int lo = 0, hi = count;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2;
            if (stamps[mid] < t) lo = mid + 1;
            else hi = mid;
        }
        if (lo < count && stamps[lo] == t) {
            printf("%d\n", values[lo]);
        } else if (lo == 0 || lo == count || stamps[lo] - stamps[lo - 1] > max_gap) {
            puts("NA");
        } else {
            int left = stamps[lo - 1], right = stamps[lo];
            const int64_t numerator = (int64_t)(right - t) * values[lo - 1]
                                    + (int64_t)(t - left) * values[lo];
            printf("%lld\n", (long long)round_even(numerator, right - left));
        }
    }
    return 0;
}
