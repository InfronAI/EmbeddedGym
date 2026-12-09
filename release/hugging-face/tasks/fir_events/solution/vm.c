#include "gym.h"

/* The application loads either FIR/ABOVE or FIR/MAGNITUDE/ABOVE. Dispatch
 * once per block, retaining the same signed comparison for the first form. */
void evaluate(const uint8_t *ops, unsigned count, const Signal *s,
              unsigned n, int32_t threshold, Output *out) {
    fir_block(s, n, out->filtered);
    const int magnitude = count == 3 && ops[1] == MAGNITUDE;
    for (unsigned i = 0; i < n; ++i) {
        int32_t value = out->filtered[i];
        if (magnitude && value < 0) value = -value;
        out->event[i] = value > threshold;
    }
}
