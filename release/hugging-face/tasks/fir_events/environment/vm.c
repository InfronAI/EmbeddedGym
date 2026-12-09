#include "gym.h"

void evaluate(const uint8_t *ops, unsigned count, const Signal *s,
              unsigned n, int32_t threshold, Output *out) {
    for (unsigned i = 0; i < n; ++i) {
        int32_t acc = 0;
        for (unsigned pc = 0; pc < count; ++pc) {
            switch (ops[pc]) {
            case FIR:
                acc = dot64(s->window + i, s->coeff);
                out->filtered[i] = acc;
                break;
            case MAGNITUDE:
                if (acc < 0) acc = -acc;
                break;
            case ABOVE:
                out->event[i] = acc > threshold;
                break;
            }
        }
    }
}
