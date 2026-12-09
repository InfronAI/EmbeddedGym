#include "gym.h"

int32_t dot64(const int16_t *x, const int16_t *coeff) {
    int32_t even = 0, odd = 0;
    for (unsigned k = 0; k < GYM_TAPS; k += 2) {
        even += (int32_t)x[k] * coeff[k];
        odd += (int32_t)x[k + 1] * coeff[k + 1];
    }
    return even + odd;
}

void fir_block(const Signal *s, unsigned n, int32_t *filtered) {
    unsigned i = 0;
    for (; i + 3 < n; i += 4) {
        int32_t a = 0, b = 0, c = 0, d = 0;
        for (unsigned k = 0; k < GYM_TAPS; ++k) {
            int32_t w = s->coeff[k];
            const int16_t *x = &s->window[i + k];
            a += w * x[0]; b += w * x[1];
            c += w * x[2]; d += w * x[3];
        }
        filtered[i] = a; filtered[i + 1] = b;
        filtered[i + 2] = c; filtered[i + 3] = d;
    }
    for (; i < n; ++i)
        filtered[i] = dot64(s->window + i, s->coeff);
}
