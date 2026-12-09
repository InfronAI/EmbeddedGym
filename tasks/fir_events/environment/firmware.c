#include "gym.h"

int32_t dot64(const int16_t *x, const int16_t *coeff) {
    int32_t sum = 0;
    for (unsigned k = 0; k < GYM_TAPS; ++k)
        sum += (int32_t)x[k] * coeff[k];
    return sum;
}

void fir_block(const Signal *s, unsigned n, int32_t *filtered) {
    for (unsigned i = 0; i < n; ++i)
        filtered[i] = dot64(s->window + i, s->coeff);
}
